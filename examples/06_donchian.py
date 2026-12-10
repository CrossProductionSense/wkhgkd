# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
import _bootstrap
from _data import sample_ohlcv
from quant.strategies import donchian_signal

data=sample_ohlcv(); print(donchian_signal(data,donchian_entry=55,donchian_exit=20).diff().value_counts())
