import numpy as np

class ValuationAgent:
    def __init__(self):
        self.name = 'ValuationAgent'

    def analyze_prices(self, df):
        if df is None or df.empty:
            return {'cumulative_return':0,'annualized_return':0,'annualized_vol':0,'sharpe':0}
        returns = df['Close'].pct_change().dropna()
        cum = (1+returns).prod() - 1
        n = returns.shape[0]
        ann_ret = (1 + cum) ** (252 / n) - 1 if n>0 else 0.0
        ann_vol = returns.std() * np.sqrt(252) if n>0 else 0.0
        sharpe = ann_ret / (ann_vol + 1e-9) if ann_vol>0 else 0.0
        return {'cumulative_return':float(cum),'annualized_return':float(ann_ret),'annualized_vol':float(ann_vol),'sharpe':float(sharpe)}

    def analyze(self, df):
        m = self.analyze_prices(df)
        s = m['sharpe']
        if s>0.6:
            decision='BUY'
        elif s<-0.2:
            decision='SELL'
        else:
            decision='HOLD'
        conf = min(0.98, max(0.2, abs(s)/2))
        rationale = f"Sharpe: {s:.2f}, AnnRet: {m['annualized_return']:.2%}, AnnVol: {m['annualized_vol']:.2%}"
        return {'agent':self.name,'decision':decision,'confidence':conf,'rationale':rationale,'short_rationale':rationale,'metrics':m}
