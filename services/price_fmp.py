import os, requests
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()
FMP_KEY = os.getenv('FMP_API_KEY')
BASE = 'https://financialmodelingprep.com/api/v3'

def _fetch_historical_fmp(ticker, from_date, to_date):
    if not FMP_KEY:
        raise RuntimeError('FMP_API_KEY missing in environment')
    symbol = ticker
    url = f"{BASE}/historical-price-full/{symbol}?from={from_date}&to={to_date}&apikey={FMP_KEY}"
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    data = r.json()
    if not data:
        return pd.DataFrame()
    if isinstance(data, dict) and 'historical' in data:
        rows = data['historical']
    elif isinstance(data, list) and len(data)>0 and 'historical' in data[0]:
        rows = data[0]['historical']
    else:
        return pd.DataFrame()
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    df['date'] = pd.to_datetime(df['date'])
    df = df.set_index('date').sort_index()
    df = df.rename(columns={'open':'Open','high':'High','low':'Low','close':'Close','volume':'Volume'})
    return df[['Open','High','Low','Close','Volume']]

def fetch_ohlcv_fmp(ticker, start_date, end_date):
    return _fetch_historical_fmp(ticker, start_date, end_date)

def fetch_benchmark_fmp(bench_ticker, start_date=None, end_date=None):
    if not start_date:
        start_date = (datetime.now().date().replace(year=datetime.now().year-1)).isoformat()
    if not end_date:
        end_date = datetime.now().date().isoformat()
    return _fetch_historical_fmp(bench_ticker, start_date, end_date)
