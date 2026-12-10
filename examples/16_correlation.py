import pandas as pd
from _data import sample_ohlcv

returns={f"asset_{seed}":sample_ohlcv(seed=seed).close.pct_change() for seed in range(1,5)}
print(pd.DataFrame(returns).corr())
