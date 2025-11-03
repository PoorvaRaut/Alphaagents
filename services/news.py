import feedparser
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from urllib.parse import quote_plus

analyzer = SentimentIntensityAnalyzer()

def fetch_news_articles(ticker, max_items=8):
    query = quote_plus(f"{ticker} India stock")
    rss_url = f"https://news.google.com/rss/search?q={query}&hl=en-IN&gl=IN&ceid=IN:en"
    d = feedparser.parse(rss_url)
    articles = []
    for e in d.entries[:max_items]:
        title = e.get('title','')
        summary = e.get('summary','')
        link = e.get('link','')
        pub = e.get('published','')
        txt = title + '. ' + summary
        vs = analyzer.polarity_scores(txt)
        sentiment = 'Positive' if vs['compound']>0.05 else ('Negative' if vs['compound']<-0.05 else 'Neutral')
        articles.append({'title':title,'summary':summary,'link':link,'published':pub,'vader':vs,'sentiment':sentiment})
    return articles
