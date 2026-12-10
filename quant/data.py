# free signals: https://194-242-56-10.sslip.io/m/gh
"""
行情数据模块（Tushare Pro）

你需要记住的核心概念：
- OHLCV：Open/High/Low/Close/Volume，日线最常用的五列
- ts_code：Tushare 股票/指数代码，如 000300.SH、600519.SH
- 前复权（qfq）：把历史价格按最新股本口径调整，让涨跌幅连续、可算收益
  （不复权的价格遇到分红送股会出现「假下跌」）
"""

from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import tushare as ts

# 本地缓存目录：同一标的同一区间只请求一次，省积分、也更快
CACHE_DIR = Path("data/cache")
ENV_PATH = Path(".env")

# A 股/境内指数 → index_daily；个股/ETF → daily + adj_factor
INDEX_CODES = {
    "000001.SH",  # 上证指数
    "399001.SZ",  # 深证成指
    "000300.SH",  # 沪深300
    "000905.SH",  # 中证500
    "000852.SH",  # 中证1000
    "399006.SZ",  # 创业板指
    "000016.SH",  # 上证50
    "000688.SH",  # 科创50
}

# 国际指数 → index_global（Tushare 代码，无交易所后缀）
GLOBAL_INDEX_CODES = {
    "HKTECH",  # 恒生科技
    "HSI",  # 恒生指数
    "SPX",  # 标普500
    "IXIC",  # 纳斯达克
    "DJI",  # 道琼斯
    "N225",  # 日经225
}


def _load_dotenv(path: Path = ENV_PATH) -> None:
    """把 .env 里的 KEY=VALUE 读进环境变量（不覆盖已有环境变量）。"""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key, value = key.strip(), value.strip().strip("'").strip('"')
        if key and key not in os.environ:
            os.environ[key] = value


def get_token() -> str:
    """优先读环境变量 TUSHARE_TOKEN，否则从 .env 加载。"""
    _load_dotenv()
    token = os.environ.get("TUSHARE_TOKEN", "").strip()
    if not token:
        raise RuntimeError(
            "未找到 TUSHARE_TOKEN。请在项目根目录创建 .env：\n"
            "  TUSHARE_TOKEN=你的token\n"
            "或执行：export TUSHARE_TOKEN=你的token"
        )
    return token


def get_pro() -> "ts.pro_api":
    """创建 Tushare Pro API 客户端。"""
    return ts.pro_api(get_token())


def _to_ts_date(date: str | None) -> str | None:
    """'2018-01-01' → '20180101'（Tushare 要求的日期格式）。"""
    if date is None:
        return None
    return date.replace("-", "")


def _normalize_ohlcv(df: pd.DataFrame, symbol: str) -> pd.DataFrame:
    """
    统一成回测引擎需要的格式：
    - 索引 = 交易日（按时间升序）
    - 列 = open/high/low/close/volume
    """
    out = df.copy()
    out["trade_date"] = pd.to_datetime(out["trade_date"])
    out = out.set_index("trade_date").sort_index()
    out.index.name = "date"
    # 部分国际指数成交量为空，填 0 以便策略/回测不中断
    if "volume" not in out.columns:
        out["volume"] = 0.0
    out["volume"] = out["volume"].fillna(0.0)
    out = out[["open", "high", "low", "close", "volume"]].astype(float)
    out.attrs["symbol"] = symbol
    # 价格缺失的行丢掉；成交量已填 0，不再因 volume 丢数据
    return out.dropna(subset=["open", "high", "low", "close"])


def _cache_path(symbol: str, start: str, end: str | None) -> Path:
    """缓存文件名：000300_SH_2018-01-01_latest.csv"""
    end_part = end or "latest"
    safe = symbol.replace(".", "_")
    return CACHE_DIR / f"{safe}_{start}_{end_part}.csv"


def _fetch_index(pro, symbol: str, start: str, end: str | None) -> pd.DataFrame:
    """拉取境内指数日线。指数一般不需要复权。"""
    raw = pro.index_daily(
        ts_code=symbol,
        start_date=_to_ts_date(start),
        end_date=_to_ts_date(end),
    )
    if raw is None or raw.empty:
        raise ValueError(f"index_daily 无数据: {symbol}")
    # Tushare 成交量字段叫 vol，统一成 volume
    raw = raw.rename(columns={"vol": "volume"})
    return _normalize_ohlcv(raw, symbol)


def _fetch_global_index(pro, symbol: str, start: str, end: str | None) -> pd.DataFrame:
    """拉取国际指数日线（如恒生科技 HKTECH）。"""
    raw = pro.index_global(
        ts_code=symbol,
        start_date=_to_ts_date(start),
        end_date=_to_ts_date(end),
    )
    if raw is None or raw.empty:
        raise ValueError(f"index_global 无数据: {symbol}")
    raw = raw.rename(columns={"vol": "volume"})
    return _normalize_ohlcv(raw, symbol)


def _fetch_equity(pro, symbol: str, start: str, end: str | None) -> pd.DataFrame:
    """
    拉取个股/ETF 日线，并做成「前复权」价格。

    做法简述：
      前复权价 = 不复权价 × (当日复权因子 / 最新一日复权因子)
    这样最新一天价格 ≈ 市价，历史价格被同比缩放，收益连续可算。
    """
    start_d, end_d = _to_ts_date(start), _to_ts_date(end)
    raw = pro.daily(ts_code=symbol, start_date=start_d, end_date=end_d)
    if raw is None or raw.empty:
        raise ValueError(f"daily 无数据: {symbol}")

    adj = pro.adj_factor(ts_code=symbol, start_date=start_d, end_date=end_d)
    if adj is None or adj.empty:
        # 少数标的没有复权因子，只能用不复权价（学习用可接受）
        raw = raw.rename(columns={"vol": "volume"})
        return _normalize_ohlcv(raw, symbol)

    # 把复权因子拼到日线上
    merged = raw.merge(adj[["trade_date", "adj_factor"]], on="trade_date", how="left")
    merged = merged.sort_values("trade_date")
    # 个别日期可能缺因子，前后填充一下
    merged["adj_factor"] = merged["adj_factor"].ffill().bfill()
    latest = float(merged["adj_factor"].iloc[-1])
    if latest == 0:
        raise ValueError(f"异常 adj_factor: {symbol}")

    # 缩放到「以最新一天为基准」的前复权
    scale = merged["adj_factor"] / latest
    for col in ("open", "high", "low", "close"):
        merged[col] = merged[col] * scale
    merged = merged.rename(columns={"vol": "volume"})
    return _normalize_ohlcv(merged, symbol)


def download_ohlcv(
    symbol: str,
    start: str = "2018-01-01",
    end: str | None = None,
    *,
    use_cache: bool = True,
) -> pd.DataFrame:
    """
    对外主入口：下载日线 OHLCV。

    参数示例：
      symbol = "000300.SH"  # 沪深300
      symbol = "000905.SH"  # 中证500
      symbol = "HKTECH"     # 恒生科技
      symbol = "600519.SH"  # 贵州茅台
    """
    symbol = symbol.strip().upper()
    cache = _cache_path(symbol, start, end or "latest")

    # 命中缓存就直接读 CSV，不再消耗 Tushare 积分
    if use_cache and cache.exists():
        df = pd.read_csv(cache, parse_dates=["date"], index_col="date")
        df.attrs["symbol"] = symbol
        return df

    pro = get_pro()
    if symbol in INDEX_CODES:
        df = _fetch_index(pro, symbol, start, end)
    elif symbol in GLOBAL_INDEX_CODES:
        df = _fetch_global_index(pro, symbol, start, end)
    else:
        df = _fetch_equity(pro, symbol, start, end)

    if use_cache:
        cache.parent.mkdir(parents=True, exist_ok=True)
        out = df.copy()
        out.to_csv(cache)

    return df
