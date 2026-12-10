"""
策略目录

约定：每个策略函数输入行情 DataFrame，输出同索引的 signal 序列。
  signal[t] = 0.0  → 第 t 日收盘时希望空仓
  signal[t] = 1.0  → 第 t 日收盘时希望满仓
  也可以是 (0, 1) 之间的小数（如波动率目标仓位）

真正成交发生在下一根 K 线（见 backtest.py 的 shift(1)）。
"""

from .accumulate import bollinger_accumulate_signal, rsi_accumulate_signal
from .bollinger import bollinger_signal
from .buy_hold import buy_hold_signal
from .donchian import donchian_signal
from .ma_cross import ma_cross_signal
from .ma_vol_filter import ma_vol_filter_signal
from .momentum import momentum_signal
from .rsi_mean_reversion import rsi_mean_reversion_signal
from .vol_target import vol_target_signal

# 名字 → 函数，供 CLI 用 --strategy 选择（顺序即推荐学习顺序）
STRATEGIES = {
    "buy_hold": buy_hold_signal,  # 基准：一直满仓
    "ma_cross": ma_cross_signal,  # 趋势：双均线
    "rsi": rsi_mean_reversion_signal,  # 均值回归：RSI（有买有卖）
    "momentum": momentum_signal,  # 动量：近 N 日涨就持有
    "bollinger": bollinger_signal,  # 均值回归：布林带（有买有卖）
    "donchian": donchian_signal,  # 趋势：唐奇安突破
    "ma_vol_filter": ma_vol_filter_signal,  # 趋势 + 波动过滤
    "vol_target": vol_target_signal,  # 仓位：波动率目标
    "rsi_acc": rsi_accumulate_signal,  # RSI 只加仓不减仓
    "bollinger_acc": bollinger_accumulate_signal,  # 布林带只加仓不减仓
}

__all__ = [
    "STRATEGIES",
    "buy_hold_signal",
    "ma_cross_signal",
    "rsi_mean_reversion_signal",
    "momentum_signal",
    "bollinger_signal",
    "donchian_signal",
    "ma_vol_filter_signal",
    "vol_target_signal",
    "rsi_accumulate_signal",
    "bollinger_accumulate_signal",
]
