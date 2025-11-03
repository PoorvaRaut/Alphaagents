import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

HEADERS = {'User-Agent': 'alphaagents-india (raut.s.poorva@gmail.com)'}

def fetch_nse_filings(ticker):
    """
    Try to fetch latest corporate announcement page for NSE-listed company.
    Expects ticker like 'INFY.NS' or 'RELIANCE.NS' -> extracts company symbol without suffix.
    """
    try:
        base = 'https://www.nseindia.com'
        # NSE page pattern: https://www.nseindia.com/get-quotes/equity?symbol=INFY
        symbol = ticker.split('.')[0]
        search_url = f'https://www.nseindia.com/get-quotes/equity?symbol={symbol}'
        r = requests.get(search_url, headers=HEADERS, timeout=15)
        if r.status_code!=200:
            return None
        # NSE heavily uses JS; scraping HTML often misses data. Return raw html for downstream parsing/inspection.
        return {'source':'nse','raw_html':r.text}
    except Exception:
        return None

def fetch_bse_filings(ticker):
    try:
        # BSE uses company code; we will attempt to find by security code in search
        # For simplicity, try company page by name if ticker ends with .BO
        symbol = ticker.split('.')[0]
        url = f'https://www.bseindia.com/stock-share-price/stockreach_financials.aspx?scripcode=&scripname={symbol}'
        r = requests.get(url, headers=HEADERS, timeout=15)
        if r.status_code!=200:
            return None
        return {'source':'bse','raw_html':r.text}
    except Exception:
        return None

def fetch_screener_metrics(ticker):
    """
    Try Screener.in JSON by company symbol (works for many Indian companies). We will attempt to fetch the company page and parse key metrics.
    Screener URLs are like: https://www.screener.in/company/INFY/consolidated/
    """
    try:
        symbol = ticker.split('.')[0]
        url = f'https://www.screener.in/company/{symbol}/'
        r = requests.get(url, headers=HEADERS, timeout=15)
        if r.status_code!=200:
            return None
        soup = BeautifulSoup(r.text, 'html.parser')
        # Extract basic metrics table
        metrics = {}
        for table in soup.find_all('table'):
            # find rows with two tds
            for tr in table.find_all('tr'):
                tds = tr.find_all('td')
                if len(tds)==2:
                    k = tds[0].get_text(strip=True)
                    v = tds[1].get_text(strip=True)
                    metrics[k]=v
        # Return top-level company header if present
        comp = soup.find('h1')
        name = comp.get_text(strip=True) if comp else symbol
        return {'source':'screener','company':name,'metrics':metrics}
    except Exception:
        return None


def fetch_india_financials(ticker):
    # Try Screener first (structured), then NSE then BSE
    s = fetch_screener_metrics(ticker)
    if s:
        return s
    n = fetch_nse_filings(ticker)
    if n:
        return n
    b = fetch_bse_filings(ticker)
    if b:
        return b
    return None
