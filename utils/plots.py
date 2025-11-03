import plotly.graph_objects as go
import plotly.express as px

def plot_candlestick(df):
    fig = go.Figure(data=[go.Candlestick(x=df.index, open=df['Open'], high=df['High'], low=df['Low'], close=df['Close'])])
    fig.update_layout(margin=dict(l=10,r=10,t=30,b=10), height=450)
    return fig

def plot_confidence_bar(df_agents):
    fig = px.bar(df_agents, x='Agent', y='Confidence', color='Decision', text='Confidence')
    fig.update_layout(height=300, margin=dict(l=10,r=10,t=10,b=10))
    return fig

def plot_perf_compare(cum_stock, cum_bench):
    fig = go.Figure()
    if cum_stock is not None:
        fig.add_trace(go.Scatter(x=cum_stock.index, y=cum_stock.values, mode='lines', name='Stock'))
    if cum_bench is not None:
        fig.add_trace(go.Scatter(x=cum_bench.index, y=cum_bench.values, mode='lines', name='Benchmark'))
    fig.update_layout(height=350, margin=dict(l=10,r=10,t=10,b=10))
    return fig
