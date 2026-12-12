from unittest import mock

import pytest

from FinMind.data import DataLoader


@pytest.fixture
def data_loader():
    # 不帶 token、不打真的 API：建構時的登入一律 mock
    with mock.patch.object(DataLoader, "login_by_token", return_value=True):
        return DataLoader()


def _call(data_loader, **kwargs):
    with mock.patch.object(
        data_loader, "_get_stock_id_list", return_value=["2330", "2317"]
    ) as stock_list, mock.patch(
        "FinMind.data.finmind_api.async_request_get", return_value=[]
    ) as async_get, mock.patch(
        "FinMind.data.finmind_api.request_get"
    ) as sync_get:
        sync_get.return_value.json.return_value = {"data": []}
        data_loader.taiwan_stock_trading_daily_report(
            date="2026-12-11", **kwargs
        )
    return stock_list, async_get, sync_get


def test_trader_only_sends_one_filtered_request(data_loader):
    stock_list, async_get, sync_get = _call(
        data_loader, securities_trader_id="1020"
    )
    # 不展開全市場股票清單、不逐檔下載
    assert not stock_list.called
    assert not async_get.called
    params = sync_get.call_args.kwargs["params"]
    assert params["securities_trader_id"] == "1020"


def test_trader_list_only_does_not_fetch_stock_list(data_loader):
    stock_list, async_get, _ = _call(
        data_loader, securities_trader_id_list=["1020", "1021"]
    )
    assert not stock_list.called
    params_list = async_get.call_args.kwargs["params_list"]
    assert [p["securities_trader_id"] for p in params_list] == [
        "1020",
        "1021",
    ]
    assert all("data_id" not in p for p in params_list)


def test_stock_with_trader_list_keeps_stock_filter(data_loader):
    _, async_get, _ = _call(
        data_loader,
        stock_id="2330",
        securities_trader_id_list=["1020", "1021"],
    )
    params_list = async_get.call_args.kwargs["params_list"]
    assert [p["data_id"] for p in params_list] == ["2330", "2330"]


def test_stock_list_with_trader_keeps_trader_filter(data_loader):
    _, async_get, _ = _call(
        data_loader,
        stock_id_list=["2330", "2317"],
        securities_trader_id="1020",
    )
    params_list = async_get.call_args.kwargs["params_list"]
    assert [p["securities_trader_id"] for p in params_list] == [
        "1020",
        "1020",
    ]


def test_no_filter_still_expands_stock_list(data_loader):
    stock_list, async_get, _ = _call(data_loader)
    assert stock_list.called
    params_list = async_get.call_args.kwargs["params_list"]
    assert [p["data_id"] for p in params_list] == ["2330", "2317"]
    assert all("securities_trader_id" not in p for p in params_list)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"stock_id_list": ["2330"]},
        {"securities_trader_id_list": ["1020"]},
    ],
)
def test_batch_paths_forward_timeout(data_loader, kwargs):
    _, async_get, _ = _call(data_loader, timeout=5, **kwargs)
    assert async_get.call_args.kwargs["timeout"] == 5


def test_batch_timeout_none_keeps_default(data_loader):
    _, async_get, _ = _call(data_loader, stock_id_list=["2330"])
    assert async_get.call_args.kwargs["timeout"] == 60
