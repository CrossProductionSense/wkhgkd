# free signals: https://194-242-56-10.sslip.io/m/gh
"""
双均线 + 波动过滤 —— 在趋势信号上加「现在适不适合做趋势」

问题：震荡市里双均线会反复假突破。
思路：布林带带宽很窄时，市场多半在横盘；带宽相对偏大时，趋势更可能有效。

规则：
  1. 先要有双均线多头（快线 > 慢线）
  2. 且当前带宽 > 过去 bw_lookback 日带宽的中位数
  两者同时满足才满仓，否则空仓。
"""

from __future__ import annotations

import pandas as pd


def ma_vol_filter_signal(
    df: pd.DataFrame,
    *,
    fast: int = 20,
    slow: int = 60,
    bb_period: int = 20,
    bb_std: float = 2.0,
    bw_lookback: int = 120,
    **_: object,
) -> pd.Series:
    """均线多头 + 带宽高于自身历史中位数 → 满仓。"""
    if fast >= slow:
        raise ValueError(f"fast ({fast}) 必须小于 slow ({slow})")

    close = df["close"]
    ma_fast = close.rolling(fast).mean()
    ma_slow = close.rolling(slow).mean()
    trend_up = ma_fast > ma_slow

    mid = close.rolling(bb_period).mean()
    std = close.rolling(bb_period).std(ddof=0)
    # 带宽（相对中轨），衡量波动大小
    bandwidth = (2 * bb_std * std) / mid.replace(0.0, pd.NA)
    bw_median = bandwidth.rolling(bw_lookback).median()
    vol_ok = bandwidth > bw_median

    signal = (trend_up & vol_ok).astype(float)
    signal = signal.fillna(0.0)
    signal.name = "signal"
    return signal
