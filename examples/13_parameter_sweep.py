# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
import _bootstrap
from _data import sample_ohlcv
from quant.backtest import run_backtest
from quant.strategies import ma_cross_signal

data=sample_ohlcv()
for fast in (5,10,20):
 s=ma_cross_signal(data,fast=fast,slow=60); print(fast,run_backtest(data.close,s).equity.iloc[-1])
