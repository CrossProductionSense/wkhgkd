# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
import _bootstrap
from _data import sample_ohlcv
from quant.backtest import run_backtest
from quant.metrics import summarize
from quant.strategies import STRATEGIES

data=sample_ohlcv()
for name,fn in STRATEGIES.items():
 r=run_backtest(data.close,fn(data),name=name); print(name,summarize(r.equity,r.trades)["sharpe"])
