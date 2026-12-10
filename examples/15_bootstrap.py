# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
import numpy as np
from _data import sample_ohlcv

returns=sample_ohlcv().close.pct_change().dropna(); rng=np.random.default_rng(19)
outcomes=[np.prod(1+rng.choice(returns,len(returns),replace=True))-1 for _ in range(500)]
print(np.quantile(outcomes,[.05,.5,.95]))
