# free signals: https://194-242-56-10.sslip.io/m/gh
import _bootstrap
from _data import sample_ohlcv
from quant.strategies import bollinger_signal

data=sample_ohlcv(); print(bollinger_signal(data,bb_period=20,bb_std=2).tail(20))
