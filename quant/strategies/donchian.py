# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
"""
唐奇安通道突破（Donchian / 海龟简化版）—— 趋势突破入门

经典规则（只做多简化）：
  - 收盘价突破「过去 N 日最高价」→ 开多（追突破）
  - 收盘价跌破「过去 M 日最低价」→ 平仓（海龟常用 M = N/2）

通道用 shift(1) 的历史高低，避免把「当天自己」算进突破条件（防未来函数）。
"""

from __future__ import annotations

import pandas as pd


def donchian_signal(
    df: pd.DataFrame,
    *,
    donchian_entry: int = 20,
    donchian_exit: int | None = None,
    **_: object,
) -> pd.Series:
    """N 日高点突破开多，M 日低点跌破平仓。"""
    if donchian_entry < 2:
        raise ValueError("donchian_entry 至少为 2")

    # 默认出场通道是入场的一半（海龟常见设定）
    exit_n = donchian_exit if donchian_exit is not None else max(donchian_entry // 2, 2)
    if exit_n < 2:
        raise ValueError("donchian_exit 至少为 2")

    high = df["high"]
    low = df["low"]
    close = df["close"]

    # 过去 N 日最高/最低（不含当日）
    entry_line = high.shift(1).rolling(donchian_entry).max()
    exit_line = low.shift(1).rolling(exit_n).min()

    signal = pd.Series(index=df.index, dtype=float)
    pos = 0.0
    for i in range(len(close)):
        c, up, dn = close.iloc[i], entry_line.iloc[i], exit_line.iloc[i]
        if pd.isna(up) or pd.isna(dn):
            signal.iloc[i] = 0.0
            continue
        if c > up:
            pos = 1.0  # 向上突破
        elif c < dn:
            pos = 0.0  # 跌破出场通道
        signal.iloc[i] = pos

    signal.name = "signal"
    return signal
