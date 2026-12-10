# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
import _bootstrap
import pandas as pd
from _data import sample_ohlcv
from quant.dca import run_dca

data=sample_ohlcv(); multiplier=pd.Series(1.0,index=data.index)
print(run_dca(data.close,multiplier,base_amount=1000))
