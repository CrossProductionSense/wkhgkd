# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
"""
行业内相对筛选（避免跨行业硬编码 PE/ROE）

同一套绝对值不能套所有行业：
  - 银行 PE=8 算贵，火电 PE=15 可能算合理，半导体 PE=40 可能算便宜
  - ROE 同理：公用事业中枢低，制造业中枢更高

做法：在【同一 industry】内算分位，再按相对位置筛选。
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from quant.data import get_pro


def _latest_trade_date(pro, start: str = "20260601", end: str = "20261231") -> str:
    cal = pro.trade_cal(exchange="SSE", start_date=start, end_date=end)
    dates = cal[cal["is_open"] == 1]["cal_date"].tolist()
    for d in reversed(dates):
        db = pro.daily_basic(trade_date=d, fields="ts_code")
        if db is not None and len(db) > 1000:
            return d
    raise RuntimeError("找不到可用的 daily_basic 交易日")


def load_universe(
    industries: list[str] | None = None,
    *,
    trade_date: str | None = None,
) -> tuple[pd.DataFrame, str]:
    """股票列表 + 当日估值；可选限定 industry 列表。"""
    pro = get_pro()
    if trade_date is None:
        trade_date = _latest_trade_date(pro)

    basic = pro.stock_basic(
        list_status="L",
        fields="ts_code,name,industry,market,area,list_date",
    )
    if industries:
        basic = basic[basic["industry"].isin(industries)].copy()

    db = pro.daily_basic(
        trade_date=trade_date,
        fields="ts_code,trade_date,close,pe_ttm,pb,ps_ttm,total_mv,circ_mv,dv_ttm",
    )
    df = basic.merge(db, on="ts_code", how="inner")
    df["mv_yi"] = df["total_mv"] / 1e4
    return df, trade_date


def attach_fina(
    df: pd.DataFrame,
    *,
    min_mv_yi: float = 50.0,
    cache_path: Path | None = None,
    start_date: str = "20240101",
) -> pd.DataFrame:
    """
    为市值达标的股票补 ROE / 负债率等。
    结果可缓存，避免重复消耗积分。
    """
    pro = get_pro()
    cache_path = cache_path or Path("data/cache/fina_screen.csv")
    cache_path.parent.mkdir(parents=True, exist_ok=True)

    cached = pd.DataFrame()
    if cache_path.exists():
        cached = pd.read_csv(cache_path)

    need = df.loc[df["mv_yi"] >= min_mv_yi, "ts_code"]
    have = set(cached["ts_code"]) if len(cached) else set()
    todo = [c for c in need if c not in have]
    rows = []
    for i, code in enumerate(todo):
        try:
            fi = pro.fina_indicator(
                ts_code=code,
                start_date=start_date,
                fields="ts_code,end_date,roe,roa,debt_to_assets,grossprofit_margin",
            )
            if fi is None or fi.empty:
                continue
            last = fi.sort_values("end_date").iloc[-1]
            rows.append(
                {
                    "ts_code": code,
                    "roe": last["roe"],
                    "roa": last["roa"],
                    "debt_to_assets": last["debt_to_assets"],
                    "grossprofit_margin": last["grossprofit_margin"],
                    "fina_end": last["end_date"],
                }
            )
        except Exception:
            continue
        if (i + 1) % 40 == 0:
            print(f"  fina {i+1}/{len(todo)}")

    if rows:
        cached = pd.concat([cached, pd.DataFrame(rows)], ignore_index=True)
        cached = cached.drop_duplicates("ts_code", keep="last")
        cached.to_csv(cache_path, index=False)

    if len(cached) == 0:
        return df
    keep = [
        "ts_code",
        "roe",
        "roa",
        "debt_to_assets",
        "grossprofit_margin",
        "fina_end",
    ]
    keep = [c for c in keep if c in cached.columns]
    out = df.drop(columns=[c for c in keep if c != "ts_code" and c in df.columns], errors="ignore")
    return out.merge(cached[keep], on="ts_code", how="left")


def add_industry_ranks(df: pd.DataFrame) -> pd.DataFrame:
    """
    在每个 industry 内计算分位（0~1，越大越「大」）。

    pe_pct  : PE 在行业内分位（越高越贵）
    roe_pct : ROE 在行业内分位（越高越好）
    pb_pct  : PB 在行业内分位
    """
    out = df.copy()

    # 无效 PE（亏损/极端）不参与同行比较
    pe = out["pe_ttm"].where((out["pe_ttm"] > 0) & (out["pe_ttm"] < 300))
    pb = out["pb"].where((out["pb"] > 0) & (out["pb"] < 50))
    roe = out["roe"]

    out["pe_pct"] = pe.groupby(out["industry"]).rank(pct=True)
    out["pb_pct"] = pb.groupby(out["industry"]).rank(pct=True)
    out["roe_pct"] = roe.groupby(out["industry"]).rank(pct=True)

    # 行业中位数，方便对照
    out["pe_ind_med"] = pe.groupby(out["industry"]).transform("median")
    out["roe_ind_med"] = roe.groupby(out["industry"]).transform("median")
    out["n_ind"] = out.groupby("industry")["ts_code"].transform("count")
    return out


def relative_screen(
    df: pd.DataFrame,
    *,
    pe_pct_max: float = 0.50,
    roe_pct_min: float = 0.50,
    min_mv_yi: float = 50.0,
    markets: list[str] | None = None,
) -> pd.DataFrame:
    """
    相对筛选默认含义：
      - PE 低于行业内中位数（pe_pct <= 0.50）→ 同行里更便宜
      - ROE 高于行业内中位数（roe_pct >= 0.50）→ 同行里更赚钱
      - 市值底限只为流动性，不是估值标准
    """
    x = df.copy()
    if markets:
        x = x[x["market"].isin(markets)]
    x = x[x["mv_yi"] >= min_mv_yi]
    x = x[x["pe_pct"].notna() & x["roe_pct"].notna()]
    x = x[(x["pe_pct"] <= pe_pct_max) & (x["roe_pct"] >= roe_pct_min)]

    # 综合分：质量高、估值低 → 分数高
    x["score"] = x["roe_pct"] - x["pe_pct"]
    return x.sort_values(["score", "mv_yi"], ascending=[False, False])
