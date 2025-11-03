import pandas as pd

def generate_signals_csv(price_df, window=30):
    if price_df is None or price_df.empty:
        return pd.DataFrame(columns=['date','signal'])
    close = price_df['Close'].copy()
    returns = close.pct_change()
    signals = []
    dates = []
    for i in range(len(returns)):
        if i < window or pd.isna(returns.iloc[i]):
            dates.append(returns.index[i])
            signals.append(0)
            continue
        window_returns = returns.iloc[i-window+1:i+1]
        mean = window_returns.mean()
        vol = window_returns.std()
        if vol == 0 or pd.isna(vol):
            s = 0
        else:
            ann_ret = (1+mean)**252 - 1
            ann_vol = vol * (252**0.5)
            sharpe = ann_ret / (ann_vol + 1e-9)
            if sharpe > 0.6:
                s = 1
            elif sharpe < -0.2:
                s = -1
            else:
                s = 0
        dates.append(returns.index[i])
        signals.append(s)
    df = pd.DataFrame({'date':dates,'signal':signals})
    df['date'] = pd.to_datetime(df['date']).dt.date
    return df
