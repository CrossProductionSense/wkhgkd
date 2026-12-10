# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
import _bootstrap
from _data import sample_ohlcv
from quant.strategies import vol_target_signal

data=sample_ohlcv(); weights=vol_target_signal(data,target_vol=.12)
print(weights.describe())
