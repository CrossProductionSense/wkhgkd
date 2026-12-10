# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
"""Deterministic fixtures shared by the runnable examples."""
import numpy as np
import pandas as pd

def sample_ohlcv(periods=260, seed=7):
    rng=np.random.default_rng(seed)
    index=pd.bdate_range("2020-01-02", periods=periods)
    close=pd.Series(100*np.exp(np.cumsum(rng.normal(0.0003,0.012,periods))),index=index)
    return pd.DataFrame({"open":close.shift(1).fillna(close.iloc[0]),"high":close*1.01,"low":close*0.99,"close":close,"volume":rng.integers(1000,10000,periods)},index=index)
