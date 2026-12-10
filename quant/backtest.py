# free signals: https://194-242-56-10.sslip.io/m/gh
"""
回测引擎（向量化、只做多）

策略模块只负责产出每日目标仓位 signal：
  - 0.0 = 空仓（持有现金）
  - 1.0 = 满仓（把资金全部换成标的）
  - (0, 1) 之间的小数也可以（如 vol_target 的风险平价式仓位）

本模块把 signal 变成净值曲线 equity。

重要约定（入门最容易踩坑的点）：
  「今天收盘算出信号 → 明天才能成交」
  所以用 shift(1)：今天的 signal，变成明天的实际持仓。
  否则会「偷看未来」，回测虚高。
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass
class BacktestResult:
    """一次回测的结果打包。"""

    equity: pd.Series  # 净值曲线，初始一般为 1.0
    positions: pd.Series  # 每日实际持仓（已 shift，是「能拿到的仓位」）
    returns: pd.Series  # 策略每日收益率（已扣成本）
    trades: int  # 发生调仓的次数（仓位变化次数）
    name: str  # 策略名，方便打印/画图


def run_backtest(
    prices: pd.Series,
    signal: pd.Series,
    *,
    name: str = "strategy",
    commission: float = 0.0005,
    slippage: float = 0.0002,
    initial_cash: float = 1.0,
) -> BacktestResult:
    """
    只做多的日频回测。

    参数
    ----
    prices : 收盘价序列（建议前复权）
    signal : 目标仓位，取值建议在 [0, 1]
    commission : 单边佣金比例，如 0.0003 = 万一三
    slippage : 滑点近似（成交价相对收盘价的损耗）
    initial_cash : 初始净值，默认 1.0 方便看「翻了几倍」

    收益怎么算（简化版，适合学习）
    ----
    策略日收益 ≈ 持仓比例 × 标的日涨跌幅 − 交易成本
    交易成本 ≈ |仓位变化| × (佣金 + 滑点)
    """
    px = prices.astype(float)
    # 对齐日期；缺信号当空仓；限制在 [0,1]（本引擎不做空）
    target = signal.reindex(px.index).fillna(0.0).clip(0.0, 1.0)

    # 关键：信号延迟一天生效，避免未来函数
    position = target.shift(1).fillna(0.0)

    # 标的本身的日收益率：close_t / close_{t-1} - 1
    asset_ret = px.pct_change().fillna(0.0)

    # 换手 = 今天仓位相对昨天变了多少（绝对值）
    # 第一天用 fillna(position.abs())：从 0 建仓也算成本
    turnover = position.diff().abs().fillna(position.abs())
    cost = turnover * (commission + slippage)

    # 有仓才吃到涨跌；调仓当天再扣成本
    strategy_ret = position * asset_ret - cost

    # 净值 = 每日 (1+r) 连乘
    equity = (1.0 + strategy_ret).cumprod() * initial_cash
    equity.iloc[0] = initial_cash

    # 仓位有变化就算一次「交易」（学习用统计，不是券商成交笔数）
    trades = int((turnover > 1e-12).sum())
    return BacktestResult(
        equity=equity,
        positions=position,
        returns=strategy_ret,
        trades=trades,
        name=name,
    )
