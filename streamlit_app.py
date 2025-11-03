import streamlit as st
import pandas as pd
import io
from services.price_fmp import fetch_ohlcv_fmp
from services.filings_india import fetch_india_financials, fetch_screener_metrics
from services.news import fetch_news_articles
from agents.fundamental_agent import FundamentalAgent
from agents.sentiment_agent import SentimentAgent
from agents.valuation_agent import ValuationAgent
from orchestrator import Orchestrator
from utils.plots import plot_candlestick, plot_confidence_bar, plot_perf_compare
from backtester import compute_backtest_metrics
from utils.signals import generate_signals_csv

st.set_page_config(layout='wide', page_title='AlphaAgents India Edition', initial_sidebar_state='expanded')
st.title('AlphaAgents — India Edition ')

with st.sidebar:
    st.header('Controls')
    ticker = st.text_input('Ticker (use NSE format e.g. INFY.NS)', value='INFY.NS').upper().strip()
    auto_benchmark = 'NIFTYBEES.NS' if ticker.endswith('.NS') or ticker.endswith('.BO') else 'SPY'
    benchmark = st.text_input('Benchmark (auto detected)', value=auto_benchmark).upper().strip()
    start = st.date_input('Start date')
    end = st.date_input('End date')
    run = st.button('Run Analysis')
    

if not ticker:
    st.warning('Enter a ticker to begin.')
    st.stop()

price_df = pd.DataFrame()
if run:
    try:
        price_df = fetch_ohlcv_fmp(ticker, start.isoformat(), end.isoformat())
        if price_df.empty:
            st.error('No price data returned from FMP for given range. Check ticker format or FMP coverage.')
    except Exception as e:
        st.error(f'Price fetch error: {e}')

tabs = st.tabs(['Overview','Agents','Financials','News','Performance','Signals & Download'])

if run and not price_df.empty:
    # Try to fetch Indian filings and screener metrics
    fin = fetch_india_financials(ticker)
    screener = fetch_screener_metrics(ticker)

    # Prefer structured screener metrics if available
    filing_data = None
    if screener:
        filing_data = screener  # Already a dict
    elif fin:
        filing_data = fin       # Already a dict
    else:
        filing_data = {'source': 'none', 'raw_html': ''}

    news = fetch_news_articles(ticker, max_items=8)

    # Initialize agents
    fa = FundamentalAgent()
    sa = SentimentAgent()
    va = ValuationAgent()
    orchestrator = Orchestrator([fa, sa, va])

    # Run orchestrator safely
    result = orchestrator.run(ticker, filing_data, news, price_df, benchmark=benchmark)

    with tabs[0]:
        st.header(f'Overview — {ticker}')
        c1, c2 = st.columns([2,1])
        with c1:
            st.subheader('Price — Candlestick')
            st.plotly_chart(plot_candlestick(price_df), use_container_width=True)
        with c2:
            st.subheader('Final Recommendation')
            st.metric('Final Decision', result['final_decision'], delta=f"Avg Confidence: {result.get('final_confidence',0):.2f}")

    with tabs[1]:
        st.header('Agent Decisions & Confidence')
        df_agents = pd.DataFrame([{'Agent':r['agent'],'Decision':r['decision'],'Confidence':r.get('confidence',0),'Rationale':r.get('short_rationale','')} for r in result['agent_rationales']])
        st.table(df_agents[['Agent','Decision','Confidence']])
        st.plotly_chart(plot_confidence_bar(df_agents), use_container_width=True)

    with tabs[2]:
        st.header("Extracted Financial Metrics")

        if screener:
            st.subheader(f"Screener.in Metrics for {screener.get('company', ticker)}")

        # Display meta info
            st.markdown(
                f"**Source:** {screener.get('source', 'Unknown').title()}  \n"
                f"**Company:** {screener.get('company', 'N/A')}  \n"
                f"**Metrics Count:** {len(screener.get('metrics', {}))}"
                )
            metrics = screener.get("metrics", {})
            if metrics:
                # Convert metrics to DataFrame
                df_metrics = pd.DataFrame(list(metrics.items()), columns=["Metric", "Value"])
                # Dictionary to explain metric names
                metric_meaning_dict = {
                    "10 Years": "Growth over last 10 years (long-term performance)",
                    "5 Years": "Growth over last 5 years (medium-term trend)",
                    "3 Years": "Growth over last 3 years (recent trend)",
                    "TTM": "Trailing Twelve Months — performance in the last 12 months",
                    "1 Year": "Performance over the last 1 year",
                    "Last Year": "Performance in the most recent fiscal year"
                }
                # Function to interpret metric value
                def interpret_value(value):
                    try:
                        val = float(value.replace('%',''))
                    except:
                        return ""
                    if val >= 10:
                        return "Strong growth"
                    elif val >= 5:
                        return "Moderate growth"
                    elif val > 0:
                        return "Low growth"
                    else:
                        return "Negative growth"
                # Normalize metric name to remove extra colon or spaces
                def normalize_metric_name(name):
                    return name.replace(":", "").strip()
                # Add interpretation columns
                df_metrics["Metric Meaning"] = df_metrics["Metric"].apply(lambda x: metric_meaning_dict.get(normalize_metric_name(x), ""))
                df_metrics["Value Interpretation"] = df_metrics["Value"].apply(interpret_value)
                # Display beginner-friendly table
                st.table(df_metrics[["Metric", "Value", "Metric Meaning", "Value Interpretation"]])

            else:
                st.info("No detailed metrics found in Screener response.")

        elif fin:
            st.subheader("Parsed Filing from Exchange")
            st.markdown(
                f"**Source:** {fin.get('source', 'Unknown').title()}  \n"
                f"**Fetched HTML Length:** {len(fin.get('raw_html', '')):,} characters"
                )
            st.text_area("Raw Filing Extract (truncated):", fin.get("raw_html", "")[:3000])

        else:
            st.info("No filings found on NSE/BSE or Screener.")



    with tabs[3]:
        st.header('Top News & Sentiment')
        if news:
            news_df = pd.DataFrame(news)
            st.table(news_df[['published','title','link']].head(8))
        else:
            st.info('No news articles found.')

    with tabs[4]:
        st.header('Performance & Backtest vs Benchmark')
        perf = compute_backtest_metrics(price_df, benchmark)
        if perf:
            st.subheader('Key Metrics')
            st.table(pd.DataFrame([perf])[['annualized_return','annualized_vol','sharpe','beta','win_ratio','max_losing_streak']].T.rename(columns={0:'Value'}))
            st.plotly_chart(plot_perf_compare(perf['cumulative_stock'], perf['cumulative_bench']), use_container_width=True)
        else:
            st.info('Performance metrics unavailable.')

    with tabs[5]:
        st.header('Signals CSV (1=Buy, 0=Hold, -1=Sell)')
        signals_df = generate_signals_csv(price_df)
        st.dataframe(signals_df.head(200))
        csv_buf = io.StringIO()
        signals_df.to_csv(csv_buf, index=False)
        csv_bytes = csv_buf.getvalue().encode('utf-8')
        st.download_button('Download signals CSV', data=csv_bytes, file_name=f'{ticker}_signals_{start}_{end}.csv', mime='text/csv')

else:
    with tabs[0]:
        st.info('Run analysis to fetch data and generate signals.')
