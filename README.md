# AlphaAgents India Edition v2 (FMP + NSE/BSE Filings)

This version focuses fully on Indian equities.

Key features:
- Uses FMP API for OHLCV price data
- Scrapes NSE/BSE corporate filings and falls back to Screener.in when needed
- Indian-focused news (Google News India RSS)
- Multi-agent decisions (Fundamental uses Indian filings + Screener metrics, Sentiment uses Indian news, Valuation uses price data)
- Signals CSV generation (date, signal) and download button

Setup:
1. python -m venv venv
2. Activate venv
3. Create .env using .env.example and fill FMP_API_KEY
4. pip install -r requirements.txt
5. streamlit run streamlit_app.py

Notes:
- Scraping public NSE/BSE pages may be rate-limited; consider using official APIs or paid data if you need production reliability.
- Screener.in scraping works for companies that have a Screener profile (common for large Indian firms).
