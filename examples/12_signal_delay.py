# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
import _bootstrap
import pandas as pd
from _data import sample_ohlcv
from quant.backtest import run_backtest

data=sample_ohlcv(10); signal=pd.Series([0,1,0,1,0,1,0,1,0,1],index=data.index)
r=run_backtest(data.close,signal); print(pd.DataFrame({"signal":signal,"position":r.positions}))
