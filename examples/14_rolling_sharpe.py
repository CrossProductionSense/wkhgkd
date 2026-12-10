import numpy as np
from _data import sample_ohlcv

data=sample_ohlcv(); returns=data.close.pct_change(); rolling=returns.rolling(60).mean()/returns.rolling(60).std()*np.sqrt(242)
print(rolling.dropna().tail())
