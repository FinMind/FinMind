"""分 K 重取樣工具: 把 1 分 K 合成 5 / 15 / 30 / 60 分等多週期 K 線"""

import re
import typing

import numpy as np
import pandas as pd

KBAR_VALUE_COLUMNS = ["open", "high", "low", "close", "volume"]
KBAR_AGG_FUNC = {
    "open": "first",
    "high": "max",
    "low": "min",
    "close": "last",
    "volume": "sum",
}

# 台股: 09:00 開盤, 13:30 為收盤集合競價那一筆, 併入最後一根
STOCK_OPEN_MINUTE = 9 * 60
STOCK_CLOSE_MINUTE = 13 * 60 + 30
STOCK_AFTER_HOURS_MINUTE = 14 * 60 + 30
# 興櫃: 09:00 ~ 15:00 連續議價, 沒有 13:30 收盤集合競價與 14:30 盤後定價
EMERGING_CLOSE_MINUTE = 15 * 60
# 期貨: 一般盤 08:45 ~ 13:45 (匯率 / 商品期貨到 16:15),
# 盤後盤 15:00 (個股 / 匯率 / 商品期貨 17:25) ~ 隔日 05:00
FUTURES_DAY_OPEN_MINUTE = 8 * 60 + 45
FUTURES_DAY_CLOSE_MINUTE = 13 * 60 + 45
FUTURES_NIGHT_OPEN_MINUTE = 15 * 60
FUTURES_NIGHT_CLOSE_MINUTE = 5 * 60
MINUTES_PER_DAY = 24 * 60

_PERIOD_PATTERN = re.compile(
    r"^\s*(\d+)\s*(min|m|t|h|hr|hour)?\s*$", flags=re.IGNORECASE
)
_HOUR_UNITS = {"h", "hr", "hour"}


def parse_kbar_period(period: typing.Union[int, str]) -> int:
    """把週期參數轉成分鐘數

    :param period (int | str): 分鐘數 (e.g. 15),
        或字串 "15min" / "15m" / "15T" / "15" / "1h" / "1hour"
    :return: 分鐘數, 介於 1 ~ 1440
    :rtype int
    :raises ValueError: 週期格式不合法、非正整數或超過 1440 分鐘
    """
    if isinstance(period, bool):
        raise ValueError(f"不支援的 period: {period!r}")
    if isinstance(period, (int, np.integer)):
        minutes = int(period)
    elif isinstance(period, str):
        match = _PERIOD_PATTERN.match(period)
        if match is None:
            raise ValueError(
                f"不支援的 period: {period!r}, "
                '請使用分鐘數 (e.g. 15) 或 "5min", "15min", "30min", "1h"'
            )
        minutes = int(match.group(1))
        unit = (match.group(2) or "min").lower()
        if unit in _HOUR_UNITS:
            minutes *= 60
    else:
        raise ValueError(f"不支援的 period 型別: {type(period).__name__}")
    if minutes < 1 or minutes > MINUTES_PER_DAY:
        raise ValueError(f"period 必須介於 1 ~ 1440 分鐘, 收到 {period!r}")
    return minutes


def _minute_of_day(minute: pd.Series) -> np.ndarray:
    """ "HH:MM:SS" 或 "HH:MM" 字串 -> 當日第幾分鐘"""
    parts = minute.astype(str).str.split(":", expand=True)
    return (
        parts[0].astype(int).to_numpy() * 60 + parts[1].astype(int).to_numpy()
    )


def _format_minute(minutes: np.ndarray) -> np.ndarray:
    hours, mins = np.divmod(minutes.astype(int), 60)
    return np.array(
        [f"{h:02d}:{m:02d}:00" for h, m in zip(hours, mins)], dtype=object
    )


def _group_any(
    df: pd.DataFrame, group_columns: typing.List[str], mask: np.ndarray
) -> np.ndarray:
    """每列所屬分組 (同一天、同商品) 是否有任一列符合 mask"""
    if not group_columns:
        return np.full(len(df), bool(mask.any()))
    flag = pd.Series(mask, index=df.index)
    keys = [df[c] for c in group_columns]
    return (
        flag.groupby(keys, dropna=False, observed=True)
        .transform("any")
        .to_numpy()
    )


def _stock_bar_start(
    m: np.ndarray, period: int, continuous: np.ndarray
) -> np.ndarray:
    # 上市櫃: 09:00 ~ 13:30 為盤中, 13:30 收盤那一筆視為 13:29 併入最後一根;
    # 興櫃 (continuous): 09:00 ~ 15:00 連續議價, 15:00 視為 14:59
    close = np.where(continuous, EMERGING_CLOSE_MINUTE, STOCK_CLOSE_MINUTE)
    in_session = (m >= STOCK_OPEN_MINUTE) & (m <= close)
    effective = np.minimum(m, close - 1)
    start = (
        STOCK_OPEN_MINUTE + (effective - STOCK_OPEN_MINUTE) // period * period
    )
    # 盤外的資料 (e.g. 14:30 盤後定價) 不併入盤中 K 棒, 維持原時間獨立一根
    return np.where(in_session, start, m)


def _futures_bar_start(
    m: np.ndarray, period: int, long_day: np.ndarray
) -> np.ndarray:
    # 一般盤: [08:45, 15:00) 從 08:45 對齊; 13:45 收盤那一筆視為 13:44
    # 併入最後一根 (一般盤到 16:15 的商品 13:45 是盤中, 不特殊處理)
    day = (m >= FUTURES_DAY_OPEN_MINUTE) & (m < FUTURES_NIGHT_OPEN_MINUTE)
    day_effective = np.where(
        (m == FUTURES_DAY_CLOSE_MINUTE) & ~long_day, m - 1, m
    )
    day_start = (
        FUTURES_DAY_OPEN_MINUTE
        + (day_effective - FUTURES_DAY_OPEN_MINUTE) // period * period
    )
    night_evening = m >= FUTURES_NIGHT_OPEN_MINUTE
    night_morning = m <= FUTURES_NIGHT_CLOSE_MINUTE
    # 05:00 收盤那一筆視為 04:59 併入最後一根
    night_effective = np.where(m == FUTURES_NIGHT_CLOSE_MINUTE, m - 1, m)
    # 盤後盤從 15:00 起算對齊, 跨午夜接續; 00:00 以後的資料屬於下一個 date,
    # K 棒起點最早只到 00:00, 不跨日
    offset = (night_effective - FUTURES_NIGHT_OPEN_MINUTE) % MINUTES_PER_DAY
    night_start = FUTURES_NIGHT_OPEN_MINUTE + offset // period * period
    night_start = np.where(
        night_morning,
        np.maximum(night_start, MINUTES_PER_DAY) - MINUTES_PER_DAY,
        night_start,
    )
    return np.where(
        day, day_start, np.where(night_evening | night_morning, night_start, m)
    )


def resample_kbar(
    df: pd.DataFrame, period: typing.Union[int, str]
) -> pd.DataFrame:
    """把 1 分 K 重取樣成多週期 K 線 (5 / 15 / 30 / 60 分等)

    適用 ``taiwan_stock_kbar`` (台股分 K) 與 ``taiwan_futures_kbar`` (期貨分 K)
    的回傳資料 (含 ``use_object=True`` 的整日資料)。

    時間標籤慣例: ``minute`` 為 K 棒的「起始」時間, 與 1 分 K 相同
    (1 分 K 的 09:00 = 09:00:00 ~ 09:00:59 的成交, 含開盤集合競價)。
    例如 15 分 K 的 09:00 = 09:00 ~ 09:14, 09:15 = 09:15 ~ 09:29。

    切段規則:

    - 依 ``minute`` / OHLCV 以外的欄位分組 (台股: date + stock_id,
      期貨: date + futures_id + contract_date), 不跨日、不跨商品
    - 台股: 從 09:00 開盤對齊; 13:30 收盤集合競價那一筆併入最後一根
      (e.g. 60 分 K 為 09:00, 10:00, 11:00, 12:00, 13:00 五根,
      13:00 那根含 13:30); 盤外資料 (e.g. 14:30 盤後定價) 不併入,
      維持原時間獨立一根
    - 興櫃 (09:00 ~ 15:00 連續議價): 當天 13:31 ~ 14:59 有 14:30 以外的
      成交時視為連續交易, 09:00 對齊一路延伸到 15:00, 13:30 / 14:30
      不特殊處理 (e.g. 60 分 K 為 09:00 ~ 14:00 六根)
    - 期貨: 08:45 ~ 14:59 從 08:45 對齊 (e.g. 60 分 K 一般盤為
      08:45 ~ 12:45 五根), 13:45 收盤那一分鐘併入最後一根 (當天 13:46 ~
      14:59 有成交的商品, e.g. 一般盤到 16:15 的匯率 / 商品期貨, 13:45
      不特殊處理); 15:00 以後與盤後盤從 15:00 對齊, 00:00 以後屬於下一個
      date 的資料從 00:00 續接, 05:00 收盤那一分鐘併入最後一根
    - 每根 K 棒: open=第一筆, high=最高, low=最低, close=最後一筆,
      volume=加總; 沒有成交資料的時段不會產生 K 棒

    :param df (pd.DataFrame): 1 分 K 資料, 需有 minute, open, high, low,
        close, volume 欄位
    :param period (int | str): 週期, 分鐘數 (e.g. 15) 或字串
        "1min", "5min", "15min", "30min", "60min", "1h" 等, 範圍 1 ~ 1440 分鐘;
        1 分鐘時原樣回傳
    :return: 重取樣後的 K 線, 欄位與型別同輸入,
        依分組欄位與 minute 排序
    :rtype pd.DataFrame
    :raises ValueError: period 不合法或缺少必要欄位
    """
    minutes = parse_kbar_period(period)
    if minutes == 1 or df.empty:
        return df
    missing = [
        c for c in ["minute"] + KBAR_VALUE_COLUMNS if c not in df.columns
    ]
    if missing:
        raise ValueError(f"分 K 資料缺少欄位: {missing}")

    columns = list(df.columns)
    group_columns = [
        c for c in columns if c != "minute" and c not in KBAR_VALUE_COLUMNS
    ]
    m = _minute_of_day(df["minute"])
    if "futures_id" in df.columns:
        # 當天 13:46 ~ 14:59 有成交: 一般盤到 16:15 的商品
        long_day = _group_any(
            df,
            group_columns,
            (m > FUTURES_DAY_CLOSE_MINUTE) & (m < FUTURES_NIGHT_OPEN_MINUTE),
        )
        bar_start = _futures_bar_start(m, minutes, long_day)
    else:
        # 當天 13:31 ~ 14:59 有 14:30 以外的成交: 興櫃連續議價
        continuous = _group_any(
            df,
            group_columns,
            (m > STOCK_CLOSE_MINUTE)
            & (m < EMERGING_CLOSE_MINUTE)
            & (m != STOCK_AFTER_HOURS_MINUTE),
        )
        bar_start = _stock_bar_start(m, minutes, continuous)

    work = df.assign(_minute_of_day=m, _bar_start=bar_start)
    # 先依時間排序, 確保 first / last 取到正確的開收盤價
    work = work.sort_values(
        group_columns + ["_minute_of_day"], kind="mergesort"
    )
    result = (
        work.groupby(
            group_columns + ["_bar_start"],
            sort=True,
            dropna=False,
            # categorical 分組欄位只輸出有資料的組合, 不產生不存在的 K 棒
            observed=True,
        )
        .agg(KBAR_AGG_FUNC)
        .reset_index()
    )
    result["minute"] = _format_minute(result["_bar_start"].to_numpy())
    result = result[columns]
    for column in columns:
        dtype = df[column].dtype
        if result[column].dtype == dtype:
            continue
        if pd.api.types.is_integer_dtype(dtype) and len(result):
            # 加總後的 volume 超出原整數型別範圍時保留較寬的型別, 避免溢位
            info = np.iinfo(getattr(dtype, "numpy_dtype", dtype))
            values = result[column]
            if values.min() < info.min or values.max() > info.max:
                continue
        result[column] = result[column].astype(dtype)
    return result.reset_index(drop=True)


# FinMind API (/api/v4/data) 原生支援的週期; 清單外的週期由 SDK 抓 1 分 K 本機合成
API_KBAR_PERIODS = (1, 5, 10, 15, 30, 60)


def kbar_api_period(minutes: int) -> typing.Optional[str]:
    """API 支援的週期回傳 API 參數值 (e.g. "15min"), 否則回傳 None"""
    if minutes in API_KBAR_PERIODS:
        return f"{minutes}min"
    return None
