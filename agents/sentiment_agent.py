from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import numpy as np

analyzer = SentimentIntensityAnalyzer()

class SentimentAgent:
    def __init__(self):
        self.name = 'SentimentAgent'

    def analyze(self, articles):
        if not articles:
            return {'agent':self.name,'decision':'HOLD','confidence':0.25,'rationale':'No news','short_rationale':'No news'}
        scores = [a.get('vader',{}).get('compound',0) for a in articles]
        mean = float(np.mean(scores))
        conf = min(0.95, max(0.2, abs(mean)))
        if mean>0.05:
            decision='BUY'
        elif mean<-0.05:
            decision='SELL'
        else:
            decision='HOLD'
        top5 = '\n'.join([f"- {a['title']} ({a['sentiment']})" for a in articles[:5]])
        return {'agent':self.name,'decision':decision,'confidence':conf,'rationale':top5,'short_rationale':top5}
