# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""
绩效指标

看策略好不好，别只盯「总收益」。常用四件套：
1. 总收益 / CAGR —— 赚了多少、年化多少
2. 最大回撤     —— 中间最惨亏过多深（体感最重要）
3. Sharpe       —— 单位波动换来多少超额收益（风险调整后收益）
4. 波动率       —— 净值抖得厉不厉害

A 股一年大约 240+ 个交易日，这里用 242 做年化换算。
"""

from __future__ import annotations

import numpy as np
import pandas as pd

# A 股一年大约交易日数，用来把日收益「年化」
TRADING_DAYS = 242


def equity_returns(equity: pd.Series) -> pd.Series:
    """净值 → 每日收益率。"""
    return equity.pct_change().fillna(0.0)


def cagr(equity: pd.Series, periods_per_year: int = TRADING_DAYS) -> float:
    """
    复合年化收益率（CAGR）。

    含义：如果每年按同一速度增长，从起点涨到终点需要多少年化。
    公式：(期末/期初) ^ (1/年数) - 1
    """
    if len(equity) < 2 or equity.iloc[0] <= 0:
        return 0.0
    years = (len(equity) - 1) / periods_per_year
    if years <= 0:
        return 0.0
    return float((equity.iloc[-1] / equity.iloc[0]) ** (1 / years) - 1)


def max_drawdown(equity: pd.Series) -> float:
    """
    最大回撤（负数，如 -0.30 表示从高点最多跌了 30%）。

    算法：每天相对「历史最高净值」的跌幅，再取最差的一天。
    """
    peak = equity.cummax()  # 截至当天的历史峰值
    dd = equity / peak - 1.0
    return float(dd.min())


def sharpe(
    returns: pd.Series,
    risk_free: float = 0.0,
    periods_per_year: int = TRADING_DAYS,
) -> float:
    """
    年化夏普比率 ≈ sqrt(N) * 日均超额收益 / 日收益标准差。

    直觉：同样赚钱，抖得越少夏普越高。
    入门阶段无风险利率可先取 0。
    """
    excess = returns - risk_free / periods_per_year
    std = excess.std(ddof=0)
    if std == 0 or np.isnan(std):
        return 0.0
    return float(np.sqrt(periods_per_year) * excess.mean() / std)


def sortino(
    returns: pd.Series,
    risk_free: float = 0.0,
    periods_per_year: int = TRADING_DAYS,
) -> float:
    """
    Sortino：只把「下跌波动」当风险（上涨波动不惩罚）。
    比 Sharpe 更贴近「我怕亏，不怕赚」的直觉。
    """
    excess = returns - risk_free / periods_per_year
    downside = excess[excess < 0]
    downside_std = downside.std(ddof=0)
    if downside_std == 0 or np.isnan(downside_std):
        return 0.0
    return float(np.sqrt(periods_per_year) * excess.mean() / downside_std)


def calmar(equity: pd.Series) -> float:
    """Calmar = CAGR / |最大回撤|。回撤越浅、年化越高，这个数越大。"""
    mdd = abs(max_drawdown(equity))
    if mdd == 0:
        return 0.0
    return float(cagr(equity) / mdd)


def summarize(equity: pd.Series, trades: int = 0) -> dict[str, float | int]:
    """把常用指标打包成字典，供打印/对比。"""
    rets = equity_returns(equity)
    total = float(equity.iloc[-1] / equity.iloc[0] - 1) if len(equity) else 0.0
    return {
        "total_return": total,  # 区间总收益
        "cagr": cagr(equity),  # 年化
        "sharpe": sharpe(rets),
        "sortino": sortino(rets),
        "max_drawdown": max_drawdown(equity),
        "calmar": calmar(equity),
        # 年化波动率：日波动 × sqrt(一年交易日)
        "volatility": float(rets.std(ddof=0) * np.sqrt(TRADING_DAYS)),
        "trades": trades,
    }


def format_summary(name: str, stats: dict[str, float | int]) -> str:
    """一行可读的中文摘要。"""
    return (
        f"{name:16s}  "
        f"收益 {stats['total_return']:>8.1%}  "
        f"CAGR {stats['cagr']:>7.1%}  "
        f"Sharpe {stats['sharpe']:>5.2f}  "
        f"最大回撤 {stats['max_drawdown']:>7.1%}  "
        f"波动 {stats['volatility']:>6.1%}  "
        f"交易 {stats['trades']:>4d}"
    )
