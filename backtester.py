import numpy as np
import pandas as pd
from services.price_fmp import fetch_benchmark_fmp

def compute_backtest_metrics(price_df, benchmark_ticker='NIFTYBEES.NS'):
    if price_df is None or price_df.empty:
        return None
    returns = price_df['Close'].pct_change().dropna()
    cum_stock = (1+returns).cumprod()-1
    try:
        bench = fetch_benchmark_fmp(benchmark_ticker)
        bench_ret = bench['Close'].pct_change().dropna()
        cum_bench = (1+bench_ret).cumprod()-1
    except Exception:
        bench_ret = None
        cum_bench = None
    ann_ret = (1+returns.mean())**252 - 1
    ann_vol = returns.std()*np.sqrt(252)
    sharpe = ann_ret/(ann_vol+1e-9)
    beta = None
    if bench_ret is not None:
        aligned = pd.concat([returns, bench_ret], axis=1).dropna()
        if not aligned.empty:
            cov = aligned.cov().iloc[0,1]
            var = aligned.iloc[:,1].var()
            if var>0:
                beta = cov/var
    wins = (returns>0).sum()
    total = returns.shape[0]
    win_ratio = float(wins)/total if total>0 else None
    streak = 0
    max_streak = 0
    for r in returns:
        if r<0:
            streak += 1
            if streak>max_streak: max_streak=streak
        else:
            streak = 0
    return {
        'annualized_return':float(ann_ret),
        'annualized_vol':float(ann_vol),
        'sharpe':float(sharpe),
        'beta':float(beta) if beta is not None else None,
        'win_ratio':float(win_ratio) if win_ratio is not None else None,
        'max_losing_streak':int(max_streak),
        'cumulative_stock':cum_stock,
        'cumulative_bench':cum_bench
    }
