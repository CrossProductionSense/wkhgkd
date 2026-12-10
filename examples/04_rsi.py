# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
import _bootstrap
from _data import sample_ohlcv
from quant.strategies import rsi_mean_reversion_signal

data=sample_ohlcv(); print(rsi_mean_reversion_signal(data,rsi_low=30,rsi_high=70).value_counts())
