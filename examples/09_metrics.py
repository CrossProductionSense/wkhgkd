# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
import _bootstrap
from _data import sample_ohlcv
from quant.backtest import run_backtest
from quant.metrics import summarize
from quant.strategies import buy_hold_signal

data=sample_ohlcv(); r=run_backtest(data.close,buy_hold_signal(data)); print(summarize(r.equity,r.trades))
