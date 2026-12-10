# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
import _bootstrap
from _data import sample_ohlcv
from quant.backtest import run_backtest
from quant.strategies import buy_hold_signal

data=sample_ohlcv(); result=run_backtest(data["close"],buy_hold_signal(data),name="buy_hold")
print(result.equity.tail())
