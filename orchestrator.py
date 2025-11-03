def majority_vote(results):
    votes = [r['decision'] for r in results]
    buy = votes.count('BUY')
    sell = votes.count('SELL')
    hold = votes.count('HOLD')
    if buy>sell and buy>hold:
        return 'BUY'
    if sell>buy and sell>hold:
        return 'SELL'
    if hold>buy and hold>sell:
        return 'HOLD'
    return None

class Orchestrator:
    def __init__(self, agents):
        self.agents = agents

    def run(self, ticker, filing_text, news, price_df, benchmark='NIFTYBEES.NS'):
        logs = []
        results = []
        for a in self.agents:
            logs.append(f'Running agent {a.name}...')
            if a.__class__.__name__=='FundamentalAgent':
                res = a.analyze(filing_text)
            elif a.__class__.__name__=='SentimentAgent':
                res = a.analyze(news)
            elif a.__class__.__name__=='ValuationAgent':
                res = a.analyze(price_df)
            else:
                res = {'agent':getattr(a,'name',str(a)),'decision':'HOLD','confidence':0.3,'rationale':'Unknown agent type','short_rationale':'Unknown'}
            results.append(res)
            logs.append(f"Agent {res['agent']} -> {res['decision']} (conf={res.get('confidence',0):.2f})")
        mv = majority_vote(results)
        if mv is None:
            final = 'HOLD'
        else:
            final = mv
        agreeing = [r for r in results if r['decision']==final]
        if agreeing:
            final_conf = sum([r.get('confidence',0) for r in agreeing])/len(agreeing)
        else:
            final_conf = sum([r.get('confidence',0) for r in results])/len(results)
        return {'final_decision':final,'final_confidence':final_conf,'agent_rationales':results,'logs':logs}
