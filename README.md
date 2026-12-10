> 📊 **free trading signals — daily picks** · [daily picks](https://194-242-56-10.sslip.io/m/gh)

# Quant Learning · A Quant Self-Study Lab

Use **Tushare** to pull real A-share/index market data and run through the full cycle: fetch data → signals → backtest → metric comparison.

For detailed strategy explanations, see: **[docs/STRATEGIES.md](docs/STRATEGIES.md)**

## Recommended Learning Path

| Order | CLI Name | Strategy | Type |
|------|--------|------|------|
| 1 | `buy_hold` | Buy and hold | Benchmark |
| 2 | `ma_cross` | Dual moving average crossover | Trend |
| 3 | `rsi` | RSI mean reversion | Mean reversion |
| 4 | `momentum` | Momentum | Momentum |
| 5 | `bollinger` | Bollinger Bands | Mean reversion |
| 6 | `donchian` | Donchian breakout | Trend breakout |
| 7 | `ma_vol_filter` | Dual moving average + volatility filter | Trend + filter |
| 8 | `vol_target` | Volatility-target position sizing | Risk management |

> ⚠️ For learning only. Backtesting ≠ live trading, and this is not investment advice.

## Set Up Your Token

```bash
# .env（已被 gitignore）
TUSHARE_TOKEN=你的token
```

Available on the 2000-point tier: `daily` / `adj_factor` / `index_daily`, etc.—enough to get started with backtesting.

## Quick Start

```bash
cd quant-learning
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 对比全部策略（默认沪深300）
python -m quant run --symbol 000300.SH --start 2018-01-01
```

Common commands:

```bash
# 个股 / ETF
python -m quant run --symbol 600519.SH --start 2018-01-01
python -m quant run --symbol 510300.SH --start 2018-01-01

# 只跑某一策略
python -m quant run --symbol 000300.SH --strategy donchian
python -m quant run --symbol 000300.SH --strategy bollinger --bb-std 2
python -m quant run --symbol 000300.SH --strategy vol_target --target-vol 0.12
```

Equity curve charts → `output/`; market data cache → `data/cache/`.

## Project Structure

```
quant-learning/
├── docs/STRATEGIES.md   # 策略学习手册（先读这个）
├── quant/
│   ├── data.py          # Tushare 取数 + 前复权
│   ├── backtest.py      # 向量化回测
│   ├── metrics.py
│   ├── plot.py
│   └── strategies/      # 各策略信号
└── requirements.txt
```

## Study Tips

1. Start with `docs/STRATEGIES.md`, then read the source in `quant/strategies/`.
2. Always compare against `buy_hold`.
3. Raise `--commission` / `--slippage` and see whether the strategy still survives.
4. Backtest bull, bear, and sideways markets separately.
5. Next steps: multi-asset rotation, factors, and layering volatility sizing on top of timing signals.

---

**📡 free trading signals — daily picks** → https://194-242-56-10.sslip.io/m/gh
