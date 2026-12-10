# free signals: https://194-242-56-10.sslip.io/m/gh
from _data import sample_ohlcv

wealth=(1+sample_ohlcv().close.pct_change().fillna(0)).cumprod(); drawdown=wealth/wealth.cummax()-1
print(drawdown.nsmallest(5))
