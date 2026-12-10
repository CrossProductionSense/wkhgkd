# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""
命令行入口

用法：
  python -m quant run --symbol 000300.SH --start 2018-01-01

流程（读代码时按这个顺序跟）：
  1. 解析参数
  2. 下载/读缓存行情
  3. 对每个策略：算 signal → 回测 → 打指标
  4. 画净值+回撤对比图，存到 output/

策略说明见：docs/STRATEGIES.md
"""

from __future__ import annotations

import argparse
from pathlib import Path

from quant.backtest import run_backtest
from quant.data import download_ohlcv
from quant.metrics import format_summary, summarize
from quant.plot import plot_comparison
from quant.strategies import STRATEGIES


def build_parser() -> argparse.ArgumentParser:
    """定义 CLI 参数。"""
    p = argparse.ArgumentParser(description="Quant Learning — Tushare 回测学习工具")
    sub = p.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="拉数据并回测策略")
    run.add_argument(
        "--symbol",
        default="000300.SH",
        help="Tushare ts_code，如 000300.SH / 600519.SH / 510300.SH",
    )
    run.add_argument("--start", default="2018-01-01", help="起始日 YYYY-MM-DD")
    run.add_argument("--end", default=None, help="结束日 YYYY-MM-DD，默认到今天")
    run.add_argument(
        "--strategy",
        default="all",
        choices=["all", *STRATEGIES.keys()],
        help="跑全部，或只跑某一个（详见 docs/STRATEGIES.md）",
    )
    # —— 原有策略参数 ——
    run.add_argument("--fast", type=int, default=20, help="均线快线窗口")
    run.add_argument("--slow", type=int, default=60, help="均线慢线窗口")
    run.add_argument("--rsi-period", type=int, default=14, help="RSI 周期")
    run.add_argument("--rsi-low", type=float, default=30.0, help="RSI 超卖线")
    run.add_argument("--rsi-high", type=float, default=70.0, help="RSI 超买线")
    run.add_argument("--lookback", type=int, default=60, help="动量回看天数")
    # —— 新增策略参数 ——
    run.add_argument("--bb-period", type=int, default=20, help="布林带周期")
    run.add_argument("--bb-std", type=float, default=2.0, help="布林带标准差倍数")
    run.add_argument("--donchian-entry", type=int, default=20, help="唐奇安入场通道")
    run.add_argument(
        "--donchian-exit",
        type=int,
        default=None,
        help="唐奇安出场通道（默认=入场的一半）",
    )
    run.add_argument(
        "--bw-lookback",
        type=int,
        default=120,
        help="波动过滤：带宽中位数回看天数",
    )
    run.add_argument("--vol-lookback", type=int, default=20, help="波动率估计窗口")
    run.add_argument(
        "--target-vol",
        type=float,
        default=0.15,
        help="波动率目标（年化，如 0.15=15%）",
    )
    run.add_argument(
        "--add-step",
        type=float,
        default=1.0,
        help="只加仓策略：每次加仓比例，1=一次满仓，0.25=分4次",
    )
    run.add_argument("--commission", type=float, default=0.0003, help="单边佣金近似")
    run.add_argument("--slippage", type=float, default=0.0002, help="滑点近似")
    run.add_argument("--out", type=Path, default=Path("output"), help="图片输出目录")
    run.add_argument("--no-cache", action="store_true", help="忽略本地缓存，强制重拉")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command != "run":
        return 1

    # —— 1) 取数 ——
    print(f"Downloading {args.symbol} from {args.start} via Tushare ...")
    df = download_ohlcv(
        args.symbol,
        start=args.start,
        end=args.end,
        use_cache=not args.no_cache,
    )
    print(f"Bars: {len(df)}  ({df.index[0].date()} → {df.index[-1].date()})")

    # —— 2) 选策略 ——
    names = list(STRATEGIES) if args.strategy == "all" else [args.strategy]
    params = {
        "fast": args.fast,
        "slow": args.slow,
        "rsi_period": args.rsi_period,
        "rsi_low": args.rsi_low,
        "rsi_high": args.rsi_high,
        "lookback": args.lookback,
        "bb_period": args.bb_period,
        "bb_std": args.bb_std,
        "donchian_entry": args.donchian_entry,
        "donchian_exit": args.donchian_exit,
        "bw_lookback": args.bw_lookback,
        "vol_lookback": args.vol_lookback,
        "target_vol": args.target_vol,
        "add_step": args.add_step,
    }

    # —— 3) 逐个回测并打印指标 ——
    equities: dict[str, object] = {}
    print()
    print("=" * 88)
    for name in names:
        # 策略只负责信号；回测负责钱怎么变
        signal = STRATEGIES[name](df, **params)
        result = run_backtest(
            df["close"],
            signal,
            name=name,
            commission=args.commission,
            slippage=args.slippage,
        )
        stats = summarize(result.equity, trades=result.trades)
        print(format_summary(name, stats))
        equities[name] = result.equity
    print("=" * 88)

    # —— 4) 画图 ——
    safe_name = args.symbol.replace(".", "_")
    chart = plot_comparison(
        equities,  # type: ignore[arg-type]
        title=f"{args.symbol} strategy comparison",
        out_path=args.out / f"{safe_name}_comparison.png",
    )
    print(f"\nChart saved → {chart.resolve()}")
    print("策略说明 → docs/STRATEGIES.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
