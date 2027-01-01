"""InstitutionalInvestorsFollower 的買賣方向。不打 API。"""

from types import SimpleNamespace

import pandas as pd
import pytest

from FinMind import strategies
from FinMind.indicators.institutional_investors_follower import (
    add_institutional_investors_follower,
)
from FinMind.schema.data import Dataset

N_NORMAL_DAYS = 12


def _make_data(last_day_buy: int, last_day_sell: int):
    """前 12 天買賣超小幅波動, 最後一天才出現大量買超或賣超"""
    dates = pd.date_range("2024-01-01", periods=N_NORMAL_DAYS + 1)
    dates = dates.strftime("%Y-%m-%d").tolist()
    buy = [1000 + 10 * (i % 2) for i in range(N_NORMAL_DAYS)] + [last_day_buy]
    sell = [1000] * N_NORMAL_DAYS + [last_day_sell]
    stock_price = pd.DataFrame(
        {"date": dates, "stock_id": "2330", "close": 100.0}
    )
    buy_sell = pd.DataFrame(
        {
            "date": dates,
            "stock_id": "2330",
            "name": "Foreign_Investor",
            "buy": buy,
            "sell": sell,
        }
    )
    return stock_price, buy_sell


@pytest.mark.parametrize(
    "last_day_buy, last_day_sell, expected",
    [
        (100000, 1000, 1),  # 大量買超 -> 跟隨買入
        (1000, 100000, -1),  # 大量賣超 -> 跟隨賣出
        (1010, 1000, 0),  # 無異常 -> 不動作
    ],
)
def test_follow_institutional_investors(last_day_buy, last_day_sell, expected):
    stock_price, buy_sell = _make_data(last_day_buy, last_day_sell)

    strategy = strategies.InstitutionalInvestorsFollower(
        trader=None,
        stock_id="2330",
        start_date="2024-01-01",
        end_date="2024-01-31",
        data_loader=SimpleNamespace(get_data=lambda **kwargs: buy_sell.copy()),
    )
    signal = strategy.create_trade_sign(stock_price.copy())["signal"].tolist()
    assert signal == [0] * N_NORMAL_DAYS + [expected]

    # 指標與策略的方向一致
    indicator = add_institutional_investors_follower(
        stock_price.copy(),
        SimpleNamespace(
            **{Dataset.TaiwanStockInstitutionalInvestorsBuySell.value: buy_sell}
        ),
    )["InstitutionalInvestorsFollower"].tolist()
    assert indicator == signal
