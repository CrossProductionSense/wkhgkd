# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""
均值回归「只加仓、不减仓」

和普通 RSI / 布林带的区别：
  - 出现超卖信号时加仓
  - 出现超买 / 回归信号时【不卖】
  - 仓位只升不降，加满到 1.0 为止

适合：长期看好，只用均值回归找买点。
"""

from __future__ import annotations

import pandas as pd

from .rsi_mean_reversion import _rsi


def _accumulate_from_entries(
    entry: pd.Series,
    *,
    add_step: float = 1.0,
) -> pd.Series:
    """
    entry 为 True 的日子触发一次加仓，每次加 add_step，上限 1.0，从不减仓。

    add_step=1.0 → 第一次信号就满仓，之后一直拿着
    add_step=0.25 → 最多分 4 次加满
    """
    if not (0 < add_step <= 1.0):
        raise ValueError("add_step 需在 (0, 1] 内")

    pos = 0.0
    out = pd.Series(index=entry.index, dtype=float)
    for i, is_entry in enumerate(entry.fillna(False)):
        if is_entry and pos < 1.0:
            pos = min(1.0, pos + add_step)
        out.iloc[i] = pos
    out.name = "signal"
    return out


def rsi_accumulate_signal(
    df: pd.DataFrame,
    *,
    rsi_period: int = 14,
    rsi_low: float = 30.0,
    add_step: float = 1.0,
    **_: object,
) -> pd.Series:
    """RSI 跌破 rsi_low 时加仓；不因超买减仓。"""
    rsi = _rsi(df["close"], period=rsi_period)
    # 刚跌破阈值算一次入场（避免超卖区每天重复加仓）
    below = rsi < rsi_low
    entry = below & ~below.shift(1, fill_value=False)
    return _accumulate_from_entries(entry, add_step=add_step)


def bollinger_accumulate_signal(
    df: pd.DataFrame,
    *,
    bb_period: int = 20,
    bb_std: float = 2.0,
    add_step: float = 1.0,
    **_: object,
) -> pd.Series:
    """跌破布林下轨时加仓；不因回到中轨减仓。"""
    close = df["close"]
    mid = close.rolling(bb_period).mean()
    std = close.rolling(bb_period).std(ddof=0)
    lower = mid - bb_std * std
    below = close < lower
    entry = below & ~below.shift(1, fill_value=False)
    return _accumulate_from_entries(entry, add_step=add_step)
