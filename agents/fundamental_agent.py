class FundamentalAgent:
    def __init__(self):
        self.name = 'FundamentalAgent'

    def analyze(self, filing_info):
        # filing_info can be a Screener dict or raw HTML from NSE/BSE
        if not filing_info:
            return {'agent':self.name,'decision':'HOLD','confidence':0.25,'rationale':'No filings found','short_rationale':'No filings'}
        if filing_info.get('source')=='screener':
            m = filing_info.get('metrics',{})
            # simple heuristics using common keys
            score = 0
            pe = m.get('P/E') or m.get('PE') or m.get('PE (ttm)')
            roe = m.get('ROE') or m.get('Return on Equity')
            profit = m.get('Net Profit') or m.get('Profit After Tax')
            if profit and ('+' in profit or ('%' in profit and not profit.startswith('-'))):
                score += 1
            if pe:
                try:
                    pev = float(pe.split()[0].replace(',',''))
                    if pev < 25:
                        score += 1
                except:
                    pass
            conf = min(0.9, max(0.25, 0.5 + 0.2*score))
            decision = 'BUY' if score>0 else 'HOLD'
            return {'agent':self.name,'decision':decision,'confidence':conf,'rationale':'Heuristic from Screener metrics','short_rationale':'Heuristic from Screener'}
        else:
            # raw HTML fallback: simple text checks
            txt = filing_info.get('raw_html','').lower()
            score = 0
            if 'profit' in txt and 'loss' not in txt:
                score += 1
            if 'growth' in txt:
                score += 1
            if 'decline' in txt or 'loss' in txt:
                score -= 1
            conf = min(0.8, max(0.2, 0.5 + 0.2*score))
            decision = 'BUY' if score>0 else ('SELL' if score<0 else 'HOLD')
            return {'agent':self.name,'decision':decision,'confidence':conf,'rationale':'Heuristic from exchange filing page','short_rationale':'Heuristic from filings'}
