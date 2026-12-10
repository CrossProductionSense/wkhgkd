# free signals: https://194-242-56-10.sslip.io/m/gh
"""
画图：净值曲线 + 回撤曲线

上图看「赚了多少」，下图看「中间疼不疼」。
回撤 = 当前净值 / 历史最高净值 - 1（永远 ≤ 0）。
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def plot_comparison(
    equities: dict[str, pd.Series],
    *,
    title: str,
    out_path: Path,
) -> Path:
    """
    把多个策略的净值画在同一张图上对比。

    equities: {"buy_hold": 净值序列, "ma_cross": 净值序列, ...}
    返回保存后的图片路径。
    """
    out_path.parent.mkdir(parents=True, exist_ok=True)

    # 上下两个子图：上面净值（占 3 份高度），下面回撤（占 1 份）
    fig, axes = plt.subplots(
        2,
        1,
        figsize=(11, 7),
        sharex=True,
        gridspec_kw={"height_ratios": [3, 1]},
    )

    ax0, ax1 = axes

    # —— 上图：净值 ——
    for name, eq in equities.items():
        ax0.plot(eq.index, eq.values, label=name, linewidth=1.6)
    ax0.set_ylabel("Equity (normalized)")
    ax0.set_title(title)
    ax0.legend(loc="upper left", frameon=False)
    ax0.grid(True, alpha=0.25)

    # —— 下图：回撤 ——
    for name, eq in equities.items():
        dd = eq / eq.cummax() - 1.0
        ax1.plot(dd.index, dd.values, label=name, linewidth=1.2)
    ax1.set_ylabel("Drawdown")
    ax1.set_xlabel("Date")
    ax1.grid(True, alpha=0.25)

    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)  # 关掉 figure，避免在循环里内存泄漏
    return out_path
