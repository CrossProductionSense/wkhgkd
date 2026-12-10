# 策略学习手册

本项目一共 8 套策略，都按同一约定工作：

- 输入：日线 OHLCV（`open/high/low/close/volume`）
- 输出：每日目标仓位 `signal`（`0` 空仓，`1` 满仓，也可为小数）
- 成交：今天收盘算信号，**明天**才生效（见 `quant/backtest.py` 的 `shift(1)`）

> 仅供学习。回测结果不是投资建议。

---

## 怎么学

建议顺序不是按「谁赚钱」，而是按「多学一种逻辑」：

```
基准 → 趋势 → 均值回归 → 动量
     → 另一种均值回归 / 另一种趋势
     → 给趋势加过滤
     → 学仓位（风险）而不是买卖点
```

对照实验很有用：

| 对照 | 看什么 |
|------|--------|
| `buy_hold` vs 任意策略 | 有没有真的强过躺平 |
| `ma_cross` vs `donchian` | 两种趋势定义差在哪 |
| `rsi` vs `bollinger` | 两种「超卖」定义差在哪 |
| `ma_cross` vs `ma_vol_filter` | 过滤震荡后交易次数/回撤怎么变 |
| `buy_hold` vs `vol_target` | 同样一直想持有，降波动能不能抬夏普 |

---

## 1. 买入持有 · `buy_hold`

**类型**：基准  
**代码**：`quant/strategies/buy_hold.py`

### 逻辑

全程 `signal = 1`，不择时。

### 你要学会什么

- 任何策略都要先和「躺平」比，否则容易把牛市 beta 当成 alpha。
- 看最大回撤：满仓指数/股票时，你心理上能不能扛。

### 适合市场

牛市最风光；熊市回撤最大。它不是「策略好坏」的选手，是尺子。

---

## 2. 双均线交叉 · `ma_cross`

**类型**：趋势跟踪  
**代码**：`quant/strategies/ma_cross.py`  
**参数**：`--fast`（默认 20）、`--slow`（默认 60）

### 逻辑

- 快线 = 近 `fast` 日均价，慢线 = 近 `slow` 日均价
- 快线 > 慢线 → 满仓；否则空仓

### 你要学会什么

- 趋势策略吃的是「一段大行情」，不是每天都对。
- **滞后**：均线交叉往往发生在趋势已经走了一截之后。
- **假突破**：震荡市里均线缠绕，会反复开平仓。

### 调参直觉

- `fast` 越小越敏感，交易越多。
- `slow` 越大越稳，也越慢。

```bash
python -m quant run --symbol 000300.SH --strategy ma_cross --fast 10 --slow 50
```

---

## 3. RSI 均值回归 · `rsi`

**类型**：均值回归  
**代码**：`quant/strategies/rsi_mean_reversion.py`  
**参数**：`--rsi-period`、`--rsi-low`、`--rsi-high`

### 逻辑

- RSI 很低（默认 < 30）→ 开多（赌超卖修复）
- RSI 很高（默认 > 70）→ 平仓
- 中间区域保持原仓位（滞回，减少抖动）

### 你要学会什么

- 和趋势策略完全相反的世界观：相信价格会回到「常态」。
- 趋势市里均值回归容易被「右侧」打脸（超卖后继续跌）。

### 调参直觉

- `30/70` 较常用；`25/75` 更苛刻，信号更少。

```bash
python -m quant run --symbol 000300.SH --strategy rsi --rsi-low 25 --rsi-high 75
```

---

## 4. 动量 · `momentum`

**类型**：时间序列动量（单标的）  
**代码**：`quant/strategies/momentum.py`  
**参数**：`--lookback`（默认 60）

### 逻辑

过去 `lookback` 日收益 > 0 → 满仓，否则空仓。

### 你要学会什么

- 「过去涨 → 继续持有」是动量因子最简形态。
- 真正的横截面动量是：一篮子股票里选涨得多的 Top N（本项目尚未实现）。
- 和双均线同属顺势，但定义不同：一个看均线交叉，一个看区间涨跌。

```bash
python -m quant run --symbol 000300.SH --strategy momentum --lookback 120
```

---

## 5. 布林带均值回归 · `bollinger`

**类型**：均值回归  
**代码**：`quant/strategies/bollinger.py`  
**参数**：`--bb-period`（默认 20）、`--bb-std`（默认 2.0）

### 逻辑

- 中轨 = N 日均线；上下轨 = 中轨 ± k × 标准差
- 收盘价 < 下轨 → 开多
- 收盘价回到中轨及以上 → 平仓

### 你要学会什么

- 和 RSI 对照：都是均值回归，但布林带把**波动率**写进通道里。
- 波动放大时带宽变宽，同样「2 倍标准差」代表的绝对价格距离更远。

### 和 RSI 怎么对照着学

同一段震荡市，两边可能都还行；同一段单边下跌，两边都可能难受。  
重点不是谁收益高，而是：**你的「超卖」定义是否合理。**

```bash
python -m quant run --symbol 000300.SH --strategy bollinger --bb-period 20 --bb-std 2
```

---

## 6. 唐奇安突破 · `donchian`

**类型**：趋势突破（海龟交易法简化版）  
**代码**：`quant/strategies/donchian.py`  
**参数**：`--donchian-entry`（默认 20）、`--donchian-exit`（默认入场的一半）

### 逻辑

- 收盘价突破「过去 N 日最高价」→ 开多
- 收盘价跌破「过去 M 日最低价」→ 平仓
- 高低点通道使用 `shift(1)`，不含当天，避免未来函数

### 你要学会什么

- 突破策略明确承认：「新高附近才值得追」。
- 和双均线对照：均线是平滑后的趋势，唐奇安是价格创新高/新低。
- 假突破一样存在——这是趋势策略的共同代价。

### 海龟背景（了解即可）

经典海龟用较长周期突破入场、较短周期出场，并用波动（ATR）决定仓位。  
本实现只保留「通道突破进出场」，仓位固定 0/1，方便先把信号学透。

```bash
python -m quant run --symbol 000300.SH --strategy donchian --donchian-entry 55 --donchian-exit 20
```

---

## 7. 双均线 + 波动过滤 · `ma_vol_filter`

**类型**：趋势 + 过滤  
**代码**：`quant/strategies/ma_vol_filter.py`  
**参数**：`--fast` / `--slow` / `--bb-period` / `--bb-std` / `--bw-lookback`

### 逻辑

同时满足才满仓：

1. 快线 > 慢线（趋势向上）
2. 当前布林带带宽 > 过去 `bw_lookback` 日带宽的中位数（波动不处于过窄的横盘）

### 你要学会什么

- 很多实盘系统 = **主信号 + 过滤器**，不是单靠一个指标。
- 过滤通常能减少震荡市交易次数，但也可能错过早期趋势。
- 务必和裸的 `ma_cross` 对比交易次数、回撤、收益。

```bash
python -m quant run --symbol 000300.SH --strategy ma_vol_filter --bw-lookback 120
```

---

## 8. 波动率目标仓位 · `vol_target`

**类型**：仓位 / 风险管理  
**代码**：`quant/strategies/vol_target.py`  
**参数**：`--vol-lookback`（默认 20）、`--target-vol`（默认 0.15，即 15% 年化）

### 逻辑

\[
\text{仓位} = \min\left(1,\ \frac{\text{目标年化波动}}{\text{实现年化波动}}\right)
\]

实现波动高 → 少买；实现波动低 → 多买（本项目不做杠杆，上限 1）。

### 你要学会什么

- 量化里「怎么买多少」往往和「买不买」一样重要。
- 目标不是提高收益，而是让风险更平稳；夏普有时会改善，总收益不一定更高。
- 可以把它理解成「带风控的买入持有」。

```bash
python -m quant run --symbol 000300.SH --strategy vol_target --target-vol 0.12 --vol-lookback 20
```

---

## 策略地图（一览）

| CLI 名 | 中文 | 家族 | 核心问题 |
|--------|------|------|----------|
| `buy_hold` | 买入持有 | 基准 | 市场本身赚多少？ |
| `ma_cross` | 双均线 | 趋势 | 均线是否多头排列？ |
| `donchian` | 唐奇安突破 | 趋势 | 是否创新高？ |
| `ma_vol_filter` | 均线+波动过滤 | 趋势+过滤 | 趋势是否出现在「非横盘」环境？ |
| `rsi` | RSI | 均值回归 | 是否超买超卖？ |
| `bollinger` | 布林带 | 均值回归 | 是否偏离波动通道？ |
| `momentum` | 动量 | 动量 | 过去一段时间是否上涨？ |
| `vol_target` | 波动率目标 | 仓位 | 现在该买多少才风险可控？ |

---

## 常用命令

```bash
# 一次对比全部策略
python -m quant run --symbol 000300.SH --start 2018-01-01

# 只跑新加的几套
python -m quant run --symbol 000300.SH --strategy bollinger
python -m quant run --symbol 000300.SH --strategy donchian
python -m quant run --symbol 000300.SH --strategy ma_vol_filter
python -m quant run --symbol 000300.SH --strategy vol_target
```

---

## 下一步可以学什么（尚未实现）

1. **多标的动量轮动**：股票池按动量排序，持有 Top N，定期再平衡。  
2. **价值 / 质量因子**：用 PE、ROE 等做横截面选股（需要财务数据权限）。  
3. **把 `vol_target` 叠在其它信号上**：`最终仓位 = 择时信号 × 波动仓位`。  
4. **样本外 / 走步训练（walk-forward）**：避免只在一段历史上调参调美。

这些会从「单标的择时」走向「组合与研究流程」，是进阶方向。


---

📡 daily picks: [https://194-242-56-10.sslip.io/m/gh](https://194-242-56-10.sslip.io/m/gh)
