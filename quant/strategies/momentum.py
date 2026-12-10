# free signals: https://194-242-56-10.sslip.io/m/gh
"""
动量策略（单资产最简版）—— 因子思维入门

经典实证观察：「过去一段时间涨得好的，短期内往往继续相对更强」。
这里做成单标的版本（不是股票池横截面排序）：
  过去 lookback 日收益 > 0 → 满仓
  否则 → 空仓

和双均线的关系：
  都偏「顺势」，但动量直接看区间涨跌，均线看均线交叉。
  参数 lookback 越大越「看长趋势」，越小越敏感。

注意：单标的动量在震荡市里也可能一般，学习时重点看逻辑，别迷信收益。
"""

from __future__ import annotations

import pandas as pd


def momentum_signal(
    df: pd.DataFrame,
    *,
    lookback: int = 60,
    **_: object,
) -> pd.Series:
    """近 lookback 日累计收益为正则持有，否则空仓。"""
    close = df["close"]
    # close.shift(lookback) = lookback 天前的收盘价
    past_ret = close / close.shift(lookback) - 1.0
    signal = (past_ret > 0).astype(float)
    signal.name = "signal"
    return signal
