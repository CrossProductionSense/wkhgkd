# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""
买入持有（Buy & Hold）—— 所有策略的「参照组」

逻辑：从第一天到最后一天始终满仓，不择时。
作用：回答「如果我啥也不干，市场本身赚了多少？」
没有它，你很容易把牛市 beta 当成自己的 alpha。
"""

from __future__ import annotations

import pandas as pd


def buy_hold_signal(df: pd.DataFrame, **_: object) -> pd.Series:
    """每天 signal=1.0（满仓）。**_ 用来吞掉其它策略的参数，接口统一。"""
    signal = pd.Series(1.0, index=df.index, name="signal")
    return signal
