# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""
双均线交叉（Moving Average Crossover）—— 趋势跟踪入门

想法：
  短期均线代表「最近走势」，长期均线代表「大趋势」。
  短上穿长 → 趋势转多 → 做多；
  短下穿长 → 趋势转弱 → 空仓。

优点：能吃到一段大行情。
缺点：信号滞后；震荡市里容易反复打脸（假突破）。

参数直觉：
  fast 越小越敏感；slow 越大越稳、也越慢。
"""

from __future__ import annotations

import pandas as pd


def ma_cross_signal(
    df: pd.DataFrame,
    *,
    fast: int = 20,
    slow: int = 60,
    **_: object,
) -> pd.Series:
    """快线上穿慢线时满仓，否则空仓。"""
    if fast >= slow:
        raise ValueError(f"fast ({fast}) 必须小于 slow ({slow})")

    close = df["close"]
    # rolling(n).mean() = 过去 n 日收盘价的简单移动平均（SMA）
    ma_fast = close.rolling(fast).mean()
    ma_slow = close.rolling(slow).mean()

    # True/False → 1.0/0.0；前 slow 天均线算不全，结果是 NaN，后面回测会当 0
    signal = (ma_fast > ma_slow).astype(float)
    signal.name = "signal"
    return signal
