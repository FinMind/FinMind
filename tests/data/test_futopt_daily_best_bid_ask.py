from unittest import mock

import pytest

from FinMind.data import DataLoader

# 2026-12-29 期交所每日行情：臺股期貨 202701、價差合約 202701/202702
FUTURES_ROWS = [
    {
        "date": "2026-12-29",
        "futures_id": "TX",
        "contract_date": "202701",
        "open": 38720.0,
        "max": 39279.0,
        "min": 38301.0,
        "close": 39062.0,
        "spread": 1079.0,
        "spread_per": 2.84,
        "volume": 50905,
        "settlement_price": 39079.0,
        "open_interest": 123572,
        "trading_session": "position",
        "best_bid": 39059.0,
        "best_ask": 39071.0,
    },
    {
        "date": "2026-12-29",
        "futures_id": "TX",
        "contract_date": "202701/202702",
        "open": 132.0,
        "max": 136.0,
        "min": 132.0,
        "close": 136.0,
        "spread": 0.0,
        "spread_per": 0.0,
        "volume": 6,
        "settlement_price": 0.0,
        "open_interest": 0,
        "trading_session": "position",
        "best_bid": 133.0,
        "best_ask": 137.0,
    },
]
# 2026-12-29 期交所每日行情：臺指選擇權 202701 賣權 30600、35000
OPTION_ROWS = [
    {
        "date": "2026-12-29",
        "option_id": "TXO",
        "contract_date": "202701",
        "strike_price": 30600.0,
        "call_put": "put",
        "open": 100.0,
        "max": 106.0,
        "min": 75.0,
        "close": 76.0,
        "volume": 351,
        "settlement_price": 76.0,
        "open_interest": 1340,
        "trading_session": "position",
        "best_bid": 75.0,
        "best_ask": 78.0,
    },
    {
        "date": "2026-12-29",
        "option_id": "TXO",
        "contract_date": "202701",
        "strike_price": 35000.0,
        "call_put": "put",
        "open": 380.0,
        "max": 440.0,
        "min": 300.0,
        "close": 340.0,
        "volume": 327,
        "settlement_price": 340.0,
        "open_interest": 732,
        "trading_session": "position",
        "best_bid": 328.0,
        "best_ask": 346.0,
    },
]
CASES = [
    ("taiwan_futures_daily", "futures_id", "TX", FUTURES_ROWS),
    ("taiwan_option_daily", "option_id", "TXO", OPTION_ROWS),
]


@pytest.fixture
def data_loader():
    # 不帶 token、不打真的 API：建構時的登入一律 mock
    with mock.patch.object(DataLoader, "login_by_token", return_value=True):
        return DataLoader()


def _response(rows):
    response = mock.Mock()
    response.json.return_value = {"msg": "success", "status": 200, "data": rows}
    return response


@pytest.mark.parametrize("method, id_name, data_id, rows", CASES)
def test_best_bid_ask_single_id(data_loader, method, id_name, data_id, rows):
    with mock.patch(
        "FinMind.data.finmind_api.request_get", return_value=_response(rows)
    ):
        data = getattr(data_loader, method)(
            start_date="2026-12-29",
            end_date="2026-12-29",
            **{id_name: data_id},
        )
    # 欄位與順序和 API 回傳完全相同，新欄位接在 trading_session 之後
    assert list(data.columns) == list(rows[0])
    assert list(data.columns)[-3:] == [
        "trading_session",
        "best_bid",
        "best_ask",
    ]
    assert data.to_dict("records") == rows


@pytest.mark.parametrize("method, id_name, data_id, rows", CASES)
def test_best_bid_ask_id_list(data_loader, method, id_name, data_id, rows):
    with mock.patch(
        "FinMind.data.finmind_api.async_request_get",
        return_value=[_response(rows[:1]), _response(rows[1:])],
    ):
        data = getattr(data_loader, method)(
            start_date="2026-12-29",
            end_date="2026-12-29",
            **{f"{id_name}_list": [data_id, data_id]},
        )
    assert list(data.columns) == list(rows[0])
    assert data.to_dict("records") == rows
