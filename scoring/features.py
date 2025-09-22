import pandas as pd, numpy as np

def momentum(close, days=63):
    if len(close) < days+1: return np.nan
    return close.iloc[-1]/close.shift(days).iloc[-1] - 1

def sma(close, window=50):
    return close.rolling(window).mean().iloc[-1]

def volatility(close, days=30):
    r = np.log(close).diff().dropna()
    return r.tail(days).std() * (252**0.5)

# valuation: use P/E from yfinance `info` if available; otherwise compute trailing PE using last EPS.
