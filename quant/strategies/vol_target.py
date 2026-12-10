# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""
波动率目标仓位（Volatility Targeting）—— 学「仓位」而不是学「买卖点」

想法：不是猜涨跌，而是让组合的风险大致稳定。
  实现波动率高 → 少买一点；实现波动率低 → 多买一点（上限仍是满仓）。

仓位 ≈ min(1, 目标年化波动 / 实现年化波动)

这是量化里非常常见的风险控制积木，可叠在任意择时信号之上；
本文件做成独立策略：底层相当于「带风控的买入持有」。
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from quant.metrics import TRADING_DAYS


def vol_target_signal(
    df: pd.DataFrame,
    *,
    vol_lookback: int = 20,
    target_vol: float = 0.15,
    **_: object,
) -> pd.Series:
    """
    按实现波动率缩放仓位，结果在 (0, 1]（不做杠杆）。

    target_vol=0.15 表示希望组合大约维持 15% 年化波动。
    """
    if vol_lookback < 2:
        raise ValueError("vol_lookback 至少为 2")
    if target_vol <= 0:
        raise ValueError("target_vol 必须 > 0")

    close = df["close"]
    daily_ret = close.pct_change()
    # 实现年化波动 ≈ 日收益标准差 × sqrt(一年交易日)
    realized = daily_ret.rolling(vol_lookback).std(ddof=0) * np.sqrt(TRADING_DAYS)

    # 波动越高仓位越低；算不出来的早期日子先空仓
    signal = (target_vol / realized).clip(upper=1.0)
    signal = signal.replace([np.inf, -np.inf], np.nan).fillna(0.0)
    signal.name = "signal"
    return signal
