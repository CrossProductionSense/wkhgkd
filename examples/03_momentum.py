# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
import _bootstrap
from _data import sample_ohlcv
from quant.backtest import run_backtest
from quant.strategies import momentum_signal

data=sample_ohlcv(); signal=momentum_signal(data,lookback=60)
print(run_backtest(data["close"],signal,name="momentum").trades)
