# free signals: https://194-242-56-10.sslip.io/m/gh
import _bootstrap
import pandas as pd
from _data import sample_ohlcv
from quant.backtest import run_backtest

data=sample_ohlcv(); target=pd.Series(.35,index=data.index)
print(run_backtest(data.close,target,name="fractional").positions.tail())
