"""台股即時報價 snapshot 查權證：權證代號（6 碼）與個股混查時的 request 參數。

全部 mock，不呼叫真實 FinMind API。
"""

import json
from unittest import mock

import pandas as pd
import pytest
import requests

import FinMind.data.finmind_api as finmind_api
from FinMind.data import DataLoader

SNAPSHOT_URL = "https://api.finmindtrade.com/api/v4/taiwan_stock_tick_snapshot"


def make_row(stock_id: str, close: float) -> dict:
    return {
        "open": close,
        "high": close,
        "low": close,
        "close": close,
        "change_price": 0.0,
        "change_rate": 0.0,
        "average_price": close,
        "volume": 1,
        "total_volume": 10,
        "amount": 1000,
        "total_amount": 10000,
        "yesterday_volume": 5.0,
        "buy_price": close,
        "buy_volume": 1.0,
        "sell_price": close,
        "sell_volume": 1.0,
        "volume_ratio": 2.0,
        "date": "2026-12-14 10:00:00.000",
        "stock_id": stock_id,
        "TickType": 1,
    }


def make_response(rows: list) -> requests.Response:
    response = requests.Response()
    response.status_code = 200
    response._content = json.dumps(
        {"msg": "success", "status": 200, "data": rows}, ensure_ascii=False
    ).encode("utf-8")
    response.encoding = "utf-8"
    return response


@pytest.fixture
def data_loader():
    # 不帶 token、不打真的 API：建構時的登入與 session.get 一律 mock
    with mock.patch.object(DataLoader, "login_by_token", return_value=True):
        return DataLoader()


@pytest.fixture(autouse=True)
def reset_profile_notice_flag():
    finmind_api._realtime_profile_notice_logged = False
    yield
    finmind_api._realtime_profile_notice_logged = False


def get_snapshot(data_loader, rows: list, **kwargs):
    with mock.patch.object(
        data_loader._FinMindApi__session,
        "get",
        return_value=make_response(rows),
    ) as mock_get:
        df = data_loader.taiwan_stock_tick_snapshot(**kwargs)
    assert mock_get.call_count == 1
    url = mock_get.call_args.args[0]
    params = mock_get.call_args.kwargs["params"]
    return df, url, params


def encoded_query(url: str, params: dict) -> str:
    """requests 實際送出的 query string。"""
    prepared = requests.Request("GET", url, params=params).prepare()
    return prepared.url.split("?", 1)[1]


@pytest.mark.parametrize("warrant_id", ["030001", "05170T", "04609T"])
def test_tick_snapshot_single_warrant_params(data_loader, warrant_id):
    df, url, params = get_snapshot(
        data_loader, [make_row(warrant_id, 1.23)], stock_id=warrant_id
    )
    assert url == SNAPSHOT_URL
    assert params["dataset"] == "taiwan_stock_tick_snapshot"
    # 權證代號原樣送出：保留開頭 0 與英文字母，不轉型、不截斷
    assert params["data_id"] == warrant_id
    assert f"data_id={warrant_id}" in encoded_query(url, params).split("&")
    assert df["stock_id"].tolist() == [warrant_id]


def test_tick_snapshot_stock_and_warrant_mixed_list_params(data_loader):
    data_id = ["2330", "030001", "05170T", "0050", "04609T"]
    rows = [make_row(stock_id, 1.0 + i) for i, stock_id in enumerate(data_id)]
    df, url, params = get_snapshot(data_loader, rows, stock_id=data_id)
    assert url == SNAPSHOT_URL
    assert params["data_id"] == data_id
    query = encoded_query(url, params).split("&")
    assert [item for item in query if item.startswith("data_id=")] == [
        f"data_id={stock_id}" for stock_id in data_id
    ]
    # 回傳順序同請求
    assert df["stock_id"].tolist() == data_id
    assert df["close"].tolist() == [1.0, 2.0, 3.0, 4.0, 5.0]
    assert list(df.columns) == list(make_row("2330", 1.0))


def test_tick_snapshot_without_data_id_params(data_loader):
    # 不帶 data_id 時送出空字串（全部個股；不含權證）
    df, url, params = get_snapshot(data_loader, [make_row("2330", 1000.0)])
    assert url == SNAPSHOT_URL
    assert params["data_id"] == ""
    assert isinstance(df, pd.DataFrame)
