# free signals: https://194-242-56-10.sslip.io/m/gh
"""
定投回测（Dollar-Cost Averaging）

和「一把建仓」不同：每个定投日投入一笔新资金，只买不卖。
均值回归定投：用 RSI / 布林带决定「这一期多投还是少投」。

收益怎么读：
  - 简单收益 = 期末市值 / 累计投入 - 1
  - 年化 IRR  = 资金加权内部收益率（考虑钱是分批投进去的）
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from quant.strategies.rsi_mean_reversion import _rsi


@dataclass
class DcaResult:
    name: str
    equity: pd.Series  # 每日市值
    contributed: pd.Series  # 累计投入
    total_invested: float
    final_value: float
    simple_return: float  # 期末市值/累计投入 - 1
    irr: float  # 年化资金加权收益
    n_invests: int
    avg_multiplier: float


def _month_end_mask(index: pd.DatetimeIndex) -> pd.Series:
    """标记每月最后一个交易日（True=该日定投）。"""
    periods = pd.Series(index.to_period("M"), index=index)
    # 每个月度周期只保留最后一根 K 线
    return ~periods.duplicated(keep="last")


def _irr(dates: list[pd.Timestamp], cashflows: list[float]) -> float:
    """
    年化 XIRR：求 r 使 Σ cf_i / (1+r)^t_i = 0。
    约定：投入为负，期末市值为正。
    """
    if len(dates) < 2:
        return 0.0
    t0 = dates[0]
    years = np.array([(d - t0).days / 365.25 for d in dates], dtype=float)
    cfs = np.array(cashflows, dtype=float)

    def npv(r: float) -> float:
        return float(np.sum(cfs / np.power(1.0 + r, years)))

    # 二分搜索合理年化区间
    lo, hi = -0.99, 5.0
    f_lo, f_hi = npv(lo), npv(hi)
    if np.isnan(f_lo) or np.isnan(f_hi) or f_lo * f_hi > 0:
        # 退化：用简单收益按年限年化
        total_in = -cfs[cfs < 0].sum()
        total_out = cfs[cfs > 0].sum()
        if total_in <= 0 or years[-1] <= 0:
            return 0.0
        return float((total_out / total_in) ** (1 / years[-1]) - 1)

    for _ in range(80):
        mid = (lo + hi) / 2
        f_mid = npv(mid)
        if f_lo * f_mid <= 0:
            hi, f_hi = mid, f_mid
        else:
            lo, f_lo = mid, f_mid
    return float((lo + hi) / 2)


def rsi_multiplier(
    rsi: pd.Series,
    *,
    low: float = 30.0,
    high: float = 70.0,
    max_mult: float = 2.0,
    min_mult: float = 0.3,
) -> pd.Series:
    """
    RSI 越低买越多，越高买越少（线性映射到 [min_mult, max_mult]）。

    RSI <= low  → max_mult
    RSI >= high → min_mult
    中间线性过渡
    """
    span = high - low
    # 先映射到 0~1：low→0（该多买），high→1（该少买）
    x = ((rsi - low) / span).clip(0.0, 1.0)
    mult = max_mult + (min_mult - max_mult) * x
    return mult.fillna(1.0)


def bollinger_multiplier(
    close: pd.Series,
    *,
    period: int = 20,
    n_std: float = 2.0,
    max_mult: float = 2.0,
    min_mult: float = 0.3,
) -> pd.Series:
    """
    价格相对布林带位置：越靠近/跌破下轨买越多，越靠近上轨买越少。

    %B = (close - lower) / (upper - lower)
    %B=0 下轨 → max_mult；%B=1 上轨 → min_mult
    """
    mid = close.rolling(period).mean()
    std = close.rolling(period).std(ddof=0)
    upper = mid + n_std * std
    lower = mid - n_std * std
    width = (upper - lower).replace(0.0, np.nan)
    pct_b = ((close - lower) / width).clip(0.0, 1.0)
    mult = max_mult + (min_mult - max_mult) * pct_b
    return mult.fillna(1.0)


def run_dca(
    prices: pd.Series,
    multiplier: pd.Series,
    *,
    name: str = "dca",
    base_amount: float = 1.0,
) -> DcaResult:
    """
    按月定投：定投日投入 base_amount * multiplier，全部换成标的，从不卖出。
    """
    px = prices.astype(float)
    mult = multiplier.reindex(px.index).fillna(1.0)
    is_invest = _month_end_mask(px.index)

    shares = 0.0
    total_in = 0.0
    equity = []
    contributed = []
    cf_dates: list[pd.Timestamp] = []
    cf_amounts: list[float] = []
    mults: list[float] = []

    for dt, price in px.items():
        if bool(is_invest.loc[dt]) and price > 0:
            m = float(mult.loc[dt])
            amount = base_amount * m
            shares += amount / price
            total_in += amount
            cf_dates.append(pd.Timestamp(dt))
            cf_amounts.append(-amount)
            mults.append(m)
        value = shares * float(price)
        equity.append(value)
        contributed.append(total_in)

    equity_s = pd.Series(equity, index=px.index, name="equity")
    contrib_s = pd.Series(contributed, index=px.index, name="contributed")
    final_value = float(equity_s.iloc[-1]) if len(equity_s) else 0.0

    # 期末把市值算作一笔正现金流，用于 IRR
    if cf_dates:
        cf_dates.append(pd.Timestamp(px.index[-1]))
        cf_amounts.append(final_value)

    simple = final_value / total_in - 1.0 if total_in > 0 else 0.0
    return DcaResult(
        name=name,
        equity=equity_s,
        contributed=contrib_s,
        total_invested=total_in,
        final_value=final_value,
        simple_return=simple,
        irr=_irr(cf_dates, cf_amounts),
        n_invests=len(mults),
        avg_multiplier=float(np.mean(mults)) if mults else 0.0,
    )
