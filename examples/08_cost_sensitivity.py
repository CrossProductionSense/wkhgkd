# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
import _bootstrap
from _data import sample_ohlcv
from quant.backtest import run_backtest
from quant.strategies import ma_cross_signal

data=sample_ohlcv(); s=ma_cross_signal(data,fast=10,slow=30)
for cost in (0,.0005,.001): print(cost,run_backtest(data.close,s,commission=cost,slippage=cost).equity.iloc[-1])
