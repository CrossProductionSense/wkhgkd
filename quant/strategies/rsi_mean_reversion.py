# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""
RSI 均值回归 —— 和趋势策略对照着学

想法：价格偏离「常态」太远会往回靠。
  RSI 很低（超卖）→ 可能跌狠了 → 买入；
  RSI 很高（超买）→ 可能涨过头 → 卖出。

RSI（相对强弱指标）大致在 0~100：
  常用阈值：30 / 70（也可改成 25 / 75 更苛刻）。

「滞回」（hysteresis）：
  不是每天按 RSI 重新决定满/空，而是：
    RSI < low  → 开仓
    RSI > high → 平仓
    中间区域   → 保持昨天的仓位
  这样能减少在阈值附近抖来抖去。
"""

from __future__ import annotations

import pandas as pd


def _rsi(close: pd.Series, period: int = 14) -> pd.Series:
    """
    计算 RSI（Wilder 平滑的常见实现）。

    步骤：
      1. 日涨跌 delta
      2. 上涨幅度 gain、下跌幅度 loss（取绝对值）
      3. 用指数加权平均得到平均涨/跌
      4. RS = 均涨 / 均跌；RSI = 100 - 100/(1+RS)
    """
    delta = close.diff()
    gain = delta.clip(lower=0.0)  # 下跌日记 0
    loss = -delta.clip(upper=0.0)  # 上涨日记 0，下跌变成正数

    # alpha=1/period 近似 Wilder 的平滑方式
    avg_gain = gain.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()

    # 避免除以 0：把 0 换成 NA
    rs = avg_gain / avg_loss.replace(0.0, pd.NA)
    rsi = 100 - (100 / (1 + rs))
    # 算不出来的早期日子先填 50（中性），不影响后面逻辑太多
    return rsi.fillna(50.0)


def rsi_mean_reversion_signal(
    df: pd.DataFrame,
    *,
    rsi_period: int = 14,
    rsi_low: float = 30.0,
    rsi_high: float = 70.0,
    **_: object,
) -> pd.Series:
    """RSI 跌破下限开多，升破上限平仓；中间保持原仓位。"""
    if not (0 < rsi_low < rsi_high < 100):
        raise ValueError("需要满足：0 < rsi_low < rsi_high < 100")

    rsi = _rsi(df["close"], period=rsi_period)
    signal = pd.Series(index=df.index, dtype=float)

    pos = 0.0  # 当前目标仓位，按日更新
    for i, value in enumerate(rsi):
        if value < rsi_low:
            pos = 1.0  # 超卖 → 买入
        elif value > rsi_high:
            pos = 0.0  # 超买 → 卖出
        # 否则：pos 不变（滞回）
        signal.iloc[i] = pos

    signal.name = "signal"
    return signal
