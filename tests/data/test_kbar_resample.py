import json
import os
from unittest import mock

import numpy as np
import pandas as pd
import pytest

from FinMind.data import DataLoader
from FinMind.utility.kbar import parse_kbar_period, resample_kbar

STOCK_COLUMNS = [
    "date",
    "minute",
    "stock_id",
    "open",
    "high",
    "low",
    "close",
    "volume",
]
FUTURES_COLUMNS = [
    "date",
    "futures_id",
    "contract_date",
    "minute",
    "open",
    "high",
    "low",
    "close",
    "volume",
]


def _hhmm(total_minutes):
    return f"{total_minutes // 60:02d}:{total_minutes % 60:02d}:00"


def make_stock_kbar(stock_id="2330", date="2026-11-27", base=100.0):
    """模擬 TaiwanStockKBar 一天的 1 分 K:
    09:00 ~ 13:24 每分鐘一筆, 13:25 ~ 13:29 收盤集合競價無資料,
    13:30 收盤那一筆, 14:30 盤後定價一筆
    """
    minutes = list(range(9 * 60, 13 * 60 + 25)) + [13 * 60 + 30, 14 * 60 + 30]
    n = len(minutes)
    idx = np.arange(n)
    open_ = base + idx
    return pd.DataFrame(
        {
            "date": [date] * n,
            "minute": [_hhmm(m) for m in minutes],
            "stock_id": [stock_id] * n,
            "open": open_.astype(float),
            "high": (open_ + 0.5).astype(float),
            "low": (open_ - 0.5).astype(float),
            "close": (open_ + 0.25).astype(float),
            "volume": (idx + 1).astype("int64"),
        }
    )[STOCK_COLUMNS]


def expected_bar(df, start, end):
    """直接以 minute 範圍 [start, end] 篩出 1 分 K, 算出期望的 OHLCV"""
    part = df[(df["minute"] >= start) & (df["minute"] <= end)]
    return (
        part["open"].iloc[0],
        part["high"].max(),
        part["low"].min(),
        part["close"].iloc[-1],
        part["volume"].sum(),
    )


def bar_values(result, minute, **keys):
    row = result[result["minute"] == minute]
    for key, value in keys.items():
        row = row[row[key] == value]
    assert len(row) == 1
    row = row.iloc[0]
    return (row["open"], row["high"], row["low"], row["close"], row["volume"])


@pytest.fixture
def data_loader():
    # 不帶 token、不打真的 API：建構時的登入一律 mock
    with mock.patch.object(DataLoader, "login_by_token", return_value=True):
        return DataLoader()


@pytest.mark.parametrize(
    "period, expected",
    [
        (1, 1),
        (15, 15),
        (np.int64(30), 30),
        ("1min", 1),
        ("5min", 5),
        ("15min", 15),
        ("30MIN", 30),
        ("60min", 60),
        ("15m", 15),
        ("15T", 15),
        ("15", 15),
        ("1h", 60),
        ("2H", 120),
        ("1hour", 60),
        (" 5 min ", 5),
    ],
)
def test_parse_kbar_period(period, expected):
    assert parse_kbar_period(period) == expected


@pytest.mark.parametrize(
    "period",
    [0, -5, 1441, "0min", "", "abc", "5s", "1d", "1.5h", 15.0, None, True],
)
def test_parse_kbar_period_invalid(period):
    with pytest.raises(ValueError):
        parse_kbar_period(period)


@pytest.mark.parametrize(
    "period, minutes, bars",
    [
        # 09:00 ~ 13:2x 盤中 + 14:30 盤後定價一根
        ("5min", 5, 54 + 1),
        ("15min", 15, 18 + 1),
        ("30min", 30, 9 + 1),
        ("60min", 60, 5 + 1),
    ],
)
def test_resample_stock_ohlcv(period, minutes, bars):
    df = make_stock_kbar()
    result = resample_kbar(df, period)
    assert len(result) == bars
    assert list(result.columns) == STOCK_COLUMNS
    assert result.dtypes.equals(df.dtypes)
    assert result["volume"].sum() == df["volume"].sum()
    # 第一根: 09:00 ~ 09:00 + period - 1
    end = _hhmm(9 * 60 + minutes - 1)
    assert bar_values(result, "09:00:00") == expected_bar(df, "09:00:00", end)
    # 第二根
    start = _hhmm(9 * 60 + minutes)
    end = _hhmm(9 * 60 + 2 * minutes - 1)
    assert bar_values(result, start) == expected_bar(df, start, end)
    # 全部時間標籤都對齊 09:00 (14:30 盤後定價除外)
    regular = result[result["minute"] != "14:30:00"]
    offsets = regular["minute"].map(
        lambda x: int(x[:2]) * 60 + int(x[3:5]) - 9 * 60
    )
    assert (offsets % minutes == 0).all()
    assert result["minute"].is_monotonic_increasing


def test_resample_stock_closing_auction_merged_into_last_bar():
    df = make_stock_kbar()
    result = resample_kbar(df, "60min")
    assert result["minute"].tolist() == [
        "09:00:00",
        "10:00:00",
        "11:00:00",
        "12:00:00",
        "13:00:00",
        "14:30:00",
    ]
    # 13:00 那根含 13:30 收盤, close 為 13:30 的收盤價
    assert bar_values(result, "13:00:00") == expected_bar(
        df, "13:00:00", "13:30:00"
    )
    closing = df[df["minute"] == "13:30:00"].iloc[0]
    assert bar_values(result, "13:00:00")[3] == closing["close"]
    # 14:30 盤後定價不併入盤中, 原樣保留
    after_hours = df[df["minute"] == "14:30:00"].iloc[0]
    assert bar_values(result, "14:30:00") == (
        after_hours["open"],
        after_hours["high"],
        after_hours["low"],
        after_hours["close"],
        after_hours["volume"],
    )
    # 15 / 30 分: 13:30 不會自成一根
    for period in ["15min", "30min"]:
        assert "13:30:00" not in resample_kbar(df, period)["minute"].tolist()
    # 30 分 最後一根 13:00 含 13:30
    assert bar_values(resample_kbar(df, "30min"), "13:00:00") == expected_bar(
        df, "13:00:00", "13:30:00"
    )


def test_resample_multi_day_multi_stock_not_mixed():
    df = pd.concat(
        [
            make_stock_kbar("2330", "2026-11-26", base=100.0),
            make_stock_kbar("2317", "2026-11-26", base=500.0),
            make_stock_kbar("2330", "2026-11-27", base=1000.0),
            make_stock_kbar("2317", "2026-11-27", base=5000.0),
        ],
        ignore_index=True,
    )
    # 打亂順序, 確認不依賴輸入排序
    shuffled = df.sample(frac=1, random_state=0).reset_index(drop=True)
    result = resample_kbar(shuffled, "60min")
    assert len(result) == 4 * 6
    assert result[["date", "stock_id"]].drop_duplicates().values.tolist() == [
        ["2026-11-26", "2317"],
        ["2026-11-26", "2330"],
        ["2026-11-27", "2317"],
        ["2026-11-27", "2330"],
    ]
    for (date, stock_id), part in df.groupby(["date", "stock_id"]):
        assert bar_values(
            result, "09:00:00", date=date, stock_id=stock_id
        ) == expected_bar(part, "09:00:00", "09:59:00")
        assert bar_values(
            result, "13:00:00", date=date, stock_id=stock_id
        ) == expected_bar(part, "13:00:00", "13:30:00")
        assert (
            result[(result["date"] == date) & (result["stock_id"] == stock_id)][
                "volume"
            ].sum()
            == part["volume"].sum()
        )


def test_resample_one_minute_and_empty_unchanged():
    df = make_stock_kbar()
    assert resample_kbar(df, "1min") is df
    assert resample_kbar(df, 1) is df
    empty = pd.DataFrame()
    assert resample_kbar(empty, "15min") is empty


def test_resample_missing_column_raises():
    df = make_stock_kbar().drop(columns=["volume"])
    with pytest.raises(ValueError, match="volume"):
        resample_kbar(df, "15min")


def test_resample_futures_sessions():
    # 一般盤 08:45 ~ 13:44, 盤後盤 15:00 ~ 23:59 與 00:00 ~ 04:59
    minutes = (
        list(range(0, 5 * 60))
        + list(range(8 * 60 + 45, 13 * 60 + 45))
        + list(range(15 * 60, 24 * 60))
    )
    n = len(minutes)
    idx = np.arange(n)
    one = pd.DataFrame(
        {
            "date": ["2026-11-27"] * n,
            "futures_id": ["TX"] * n,
            "contract_date": ["202612"] * n,
            "minute": [_hhmm(m) for m in minutes],
            "open": (20000 + idx).astype(float),
            "high": (20001 + idx).astype(float),
            "low": (19999 + idx).astype(float),
            "close": (20000.5 + idx).astype(float),
            "volume": (idx + 1).astype("int64"),
        }
    )
    other = one.assign(contract_date="202701", volume=one["volume"] * 2)
    df = pd.concat([one, other], ignore_index=True)[FUTURES_COLUMNS]
    result = resample_kbar(df, "60min")
    assert list(result.columns) == FUTURES_COLUMNS
    assert result.dtypes.equals(df.dtypes)
    part = result[result["contract_date"] == "202612"]
    assert part["minute"].tolist() == (
        [_hhmm(h * 60) for h in range(0, 5)]
        + [_hhmm(h * 60 + 45) for h in range(8, 13)]
        + [_hhmm(h * 60) for h in range(15, 24)]
    )
    assert bar_values(part, "08:45:00") == expected_bar(
        one, "08:45:00", "09:44:00"
    )
    assert bar_values(part, "12:45:00") == expected_bar(
        one, "12:45:00", "13:44:00"
    )
    assert bar_values(part, "00:00:00") == expected_bar(
        one, "00:00:00", "00:59:00"
    )
    assert bar_values(part, "15:00:00") == expected_bar(
        one, "15:00:00", "15:59:00"
    )
    assert (
        result.groupby("contract_date")["volume"].sum().tolist()
        == df.groupby("contract_date")["volume"].sum().tolist()
    )
    # 週期無法整除時, 00:00 以後的資料從 00:00 起算, 不跨日
    assert resample_kbar(one, 7)["minute"].iloc[0] == "00:00:00"


def test_taiwan_stock_kbar_default_unchanged(data_loader):
    raw = make_stock_kbar()
    with mock.patch.object(
        data_loader, "get_data", return_value=raw
    ) as get_data:
        result = data_loader.taiwan_stock_kbar(
            stock_id="2330", date="2026-11-27"
        )
    get_data.assert_called_once_with(
        dataset="TaiwanStockKBar",
        data_id="2330",
        data_id_list=None,
        start_date="2026-11-27",
        timeout=None,
        use_async=False,
        extra_params=None,
    )
    assert result is raw


@pytest.mark.parametrize(
    "period, api_period",
    [
        ("15min", "15min"),
        (15, "15min"),
        ("15m", "15min"),
        ("5min", "5min"),
        (10, "10min"),
        ("30T", "30min"),
        ("1h", "60min"),
    ],
)
def test_taiwan_stock_kbar_period_sent_to_api(data_loader, period, api_period):
    # API 支援的週期: 把 period 傳給 API, 回傳 API 合成的結果, 不在本機重算
    api_result = resample_kbar(make_stock_kbar(), api_period)
    with mock.patch.object(
        data_loader, "get_data", return_value=api_result
    ) as get_data:
        result = data_loader.taiwan_stock_kbar(
            stock_id="2330", date="2026-11-27", period=period
        )
    get_data.assert_called_once_with(
        dataset="TaiwanStockKBar",
        data_id="2330",
        data_id_list=None,
        start_date="2026-11-27",
        timeout=None,
        use_async=False,
        extra_params={"period": api_period},
    )
    assert result is api_result


@pytest.mark.parametrize("period", [45, "2h", "7min"])
def test_taiwan_stock_kbar_period_not_in_api_resampled_locally(
    data_loader, period
):
    # API 不支援的週期: 抓 1 分 K (不帶 period) 後在本機合成
    raw = make_stock_kbar()
    with mock.patch.object(
        data_loader, "get_data", return_value=raw
    ) as get_data:
        result = data_loader.taiwan_stock_kbar(
            stock_id="2330", date="2026-11-27", period=period
        )
    assert get_data.call_args.kwargs["extra_params"] is None
    pd.testing.assert_frame_equal(result, resample_kbar(raw, period))


def test_taiwan_stock_kbar_object_period(data_loader):
    raw = pd.concat(
        [make_stock_kbar("2330"), make_stock_kbar("2317", base=50.0)],
        ignore_index=True,
    )
    with mock.patch.object(
        data_loader, "get_object", return_value=raw
    ) as get_object:
        with mock.patch.object(data_loader, "get_data") as get_data:
            result = data_loader.taiwan_stock_kbar(
                date="2026-11-27", use_object=True, period="30min"
            )
    get_object.assert_called_once_with(
        dataset="TaiwanStockKBar", date="2026-11-27", timeout=None
    )
    get_data.assert_not_called()
    pd.testing.assert_frame_equal(result, resample_kbar(raw, "30min"))
    assert len(result) == 2 * 10


def test_taiwan_stock_kbar_object_default_unchanged(data_loader):
    raw = make_stock_kbar()
    with mock.patch.object(data_loader, "get_object", return_value=raw):
        result = data_loader.taiwan_stock_kbar(
            date="2026-11-27", use_object=True
        )
    assert result is raw


@pytest.mark.parametrize("use_object", [False, True])
def test_taiwan_stock_kbar_invalid_period_raises_before_request(
    data_loader, use_object
):
    with mock.patch.object(data_loader, "get_data") as get_data:
        with mock.patch.object(data_loader, "get_object") as get_object:
            with pytest.raises(ValueError):
                data_loader.taiwan_stock_kbar(
                    stock_id="2330",
                    date="2026-11-27",
                    use_object=use_object,
                    period="7s",
                )
    get_data.assert_not_called()
    get_object.assert_not_called()


def test_taiwan_futures_kbar_period(data_loader):
    raw = pd.DataFrame(
        {
            "date": ["2026-11-27"] * 3,
            "futures_id": ["TX"] * 3,
            "contract_date": ["202612"] * 3,
            "minute": ["08:45:00", "08:46:00", "08:59:00"],
            "open": [100.0, 101.0, 102.0],
            "high": [101.0, 103.0, 102.5],
            "low": [99.0, 100.5, 101.0],
            "close": [100.5, 102.0, 101.5],
            "volume": [10, 20, 30],
        }
    )
    with mock.patch.object(
        data_loader, "get_data", return_value=raw
    ) as get_data:
        default = data_loader.taiwan_futures_kbar(
            futures_id="TX", date="2026-11-27"
        )
        assert get_data.call_args.kwargs["extra_params"] is None
        api_result = data_loader.taiwan_futures_kbar(
            futures_id="TX", date="2026-11-27", period="15min"
        )
        assert get_data.call_args.kwargs["extra_params"] == {"period": "15min"}
        local = data_loader.taiwan_futures_kbar(
            futures_id="TX", date="2026-11-27", period=45
        )
        assert get_data.call_args.kwargs["extra_params"] is None
    assert default is raw
    # API 支援的週期直接回傳 API 結果
    assert api_result is raw
    result = resample_kbar(raw, "15min")
    pd.testing.assert_frame_equal(local, resample_kbar(raw, 45))
    assert result.to_dict("records") == [
        {
            "date": "2026-11-27",
            "futures_id": "TX",
            "contract_date": "202612",
            "minute": "08:45:00",
            "open": 100.0,
            "high": 103.0,
            "low": 99.0,
            "close": 101.5,
            "volume": 60,
        }
    ]
    with mock.patch.object(data_loader, "get_object", return_value=raw):
        result_object = data_loader.taiwan_futures_kbar(
            date="2026-11-27", use_object=True, period="15min"
        )
    pd.testing.assert_frame_equal(result_object, result)
    with pytest.raises(ValueError):
        data_loader.taiwan_futures_kbar(
            futures_id="TX", date="2026-11-27", period=0
        )


# 與 API 端共用的案例: 同一組輸入 / 期望輸出, 兩邊合成結果逐列相等
with open(
    os.path.join(os.path.dirname(__file__), "kbar_resample_cases.json"),
    encoding="utf-8",
) as f:
    SHARED_CASES = json.load(f)


@pytest.mark.parametrize(
    "case", SHARED_CASES, ids=[case["name"] for case in SHARED_CASES]
)
def test_resample_shared_cases(case):
    df = pd.DataFrame(case["rows"])
    expected = pd.DataFrame(case["expected"])[list(df.columns)].astype(
        df.dtypes.to_dict()
    )
    result = resample_kbar(df, case["period"])
    pd.testing.assert_frame_equal(result, expected)
    assert result["volume"].sum() == df["volume"].sum()


@pytest.mark.parametrize("period", ["5min", "15min", "60min"])
def test_resample_shuffled_input_same_result(period):
    for case in SHARED_CASES:
        df = pd.DataFrame(case["rows"])
        shuffled = df.sample(frac=1, random_state=1).reset_index(drop=True)
        pd.testing.assert_frame_equal(
            resample_kbar(shuffled, period), resample_kbar(df, period)
        )


def test_resample_categorical_group_column_no_phantom_bars():
    # 兩檔在不同時間區段成交; stock_id 為 categorical 時不應產生不存在的 K 棒
    df = pd.DataFrame(
        {
            "date": ["2026-11-27"] * 2,
            "minute": ["09:00:00", "10:00:00"],
            "stock_id": pd.Categorical(["2330", "2317"]),
            "open": [1.0, 2.0],
            "high": [1.0, 2.0],
            "low": [1.0, 2.0],
            "close": [1.0, 2.0],
            "volume": [10, 20],
        }
    )
    result = resample_kbar(df, 60)
    assert len(result) == 2
    assert result["open"].notna().all()
    assert result["volume"].sum() == 30


@pytest.mark.parametrize("dtype", ["int16", "Int16"])
def test_resample_volume_sum_not_overflow_small_int_dtype(dtype):
    df = pd.DataFrame(
        {
            "date": ["2026-11-27"] * 2,
            "minute": ["09:00:00", "09:01:00"],
            "stock_id": ["2330"] * 2,
            "open": [1.0, 1.0],
            "high": [1.0, 1.0],
            "low": [1.0, 1.0],
            "close": [1.0, 1.0],
            "volume": pd.Series([20000, 20000], dtype=dtype),
        }
    )
    result = resample_kbar(df, 5)
    assert result["volume"].tolist() == [40000]


def _mock_async_request_get():
    return mock.patch(
        "FinMind.data.finmind_api.async_request_get", return_value=[]
    )


def test_get_data_batch_extra_params_overrides_existing_key(data_loader):
    with _mock_async_request_get() as m:
        data_loader.get_data(
            dataset="TaiwanStockKBar",
            data_id_list=["2330", "2317"],
            start_date="2026-11-27",
            extra_params={"period": "15min", "device": "custom"},
        )
    params_list = m.call_args.kwargs["params_list"]
    assert [p["period"] for p in params_list] == ["15min", "15min"]
    assert [p["device"] for p in params_list] == ["custom", "custom"]


def test_get_data_securities_trader_batch_forwards_extra_params(
    data_loader,
):
    with _mock_async_request_get() as m:
        data_loader.get_data(
            dataset="TaiwanStockTradingDailyReport",
            securities_trader_id_list=["1020", "1021"],
            start_date="2026-11-27",
            extra_params={"stock_id": "2330"},
        )
    params_list = m.call_args.kwargs["params_list"]
    assert [p["stock_id"] for p in params_list] == ["2330", "2330"]
