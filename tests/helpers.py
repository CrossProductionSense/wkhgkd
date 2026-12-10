# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
import numpy as np
import pandas as pd

def price_frame(periods=180, seed=23):
    rng=np.random.default_rng(seed)
    index=pd.bdate_range("2022-01-03",periods=periods)
    close=pd.Series(100*np.exp(np.cumsum(rng.normal(.0002,.01,periods))),index=index)
    return pd.DataFrame({"open":close.shift(1).fillna(close.iloc[0]),"high":close*1.01,"low":close*.99,"close":close,"volume":1000},index=index)
