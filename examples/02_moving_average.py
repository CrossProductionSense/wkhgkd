# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
import _bootstrap
from _data import sample_ohlcv
from quant.backtest import run_backtest
from quant.strategies import ma_cross_signal

data=sample_ohlcv(); signal=ma_cross_signal(data,fast=20,slow=60)
print(run_backtest(data["close"],signal,name="ma_cross").equity.iloc[-1])
