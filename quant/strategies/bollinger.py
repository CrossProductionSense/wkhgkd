# free signals: https://194-242-56-10.sslip.io/m/gh
"""
布林带均值回归（Bollinger Bands）

中轨 = N 日均线；上下轨 = 中轨 ± k × 标准差。
价格砸穿下轨 → 偏「超卖」→ 做多；回到中轨附近 → 平仓。

和 RSI 同属均值回归，但布林带把「波动率」显式建进通道宽度里：
波动大时带宽变宽，阈值自动变松。
"""

from __future__ import annotations

import pandas as pd


def bollinger_signal(
    df: pd.DataFrame,
    *,
    bb_period: int = 20,
    bb_std: float = 2.0,
    **_: object,
) -> pd.Series:
    """跌破下轨开多，回到中轨及以上平仓（带滞回）。"""
    if bb_period < 2:
        raise ValueError("bb_period 至少为 2")
    if bb_std <= 0:
        raise ValueError("bb_std 必须 > 0")

    close = df["close"]
    mid = close.rolling(bb_period).mean()
    std = close.rolling(bb_period).std(ddof=0)
    lower = mid - bb_std * std

    signal = pd.Series(index=df.index, dtype=float)
    pos = 0.0
    for i in range(len(close)):
        c, m, lo = close.iloc[i], mid.iloc[i], lower.iloc[i]
        if pd.isna(m) or pd.isna(lo):
            signal.iloc[i] = 0.0
            continue
        if c < lo:
            pos = 1.0  # 跌破下轨 → 开仓
        elif c >= m:
            pos = 0.0  # 回到中轨 → 平仓
        signal.iloc[i] = pos

    signal.name = "signal"
    return signal
