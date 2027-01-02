import datetime
import os
from unittest import mock

import pandas as pd
import pytest
from loguru import logger

from FinMind.data import DataLoader, FinMindApi

FINMIND_API_TOKEN = os.environ.get("FINMIND_API_TOKEN", "")


@pytest.fixture(scope="module")
def api():
    api = FinMindApi(token=FINMIND_API_TOKEN)
    return api


def test_api_data(api):
    dataset = "TaiwanStockPrice"
    data_id = "2330"
    start_date = "2020-03-10"
    end_date = "2020-03-15"
    data = api.get_data(
        dataset=dataset,
        data_id=data_id,
        start_date=start_date,
        end_date=end_date,
    )
    assert all(
        data
        == pd.DataFrame(
            {
                "date": [
                    "2020-03-10",
                    "2020-03-11",
                    "2020-03-12",
                    "2020-03-13",
                ],
                "stock_id": ["2330", "2330", "2330", "2330"],
                "Trading_Volume": [74869130, 64923710, 114173351, 151268148],
                "Trading_money": [
                    22727941511,
                    19913151529,
                    33544278206,
                    42448997546,
                ],
                "open": [301.5, 309.0, 299.0, 275.0],
                "max": [309.0, 310.5, 299.0, 294.0],
                "min": [301.0, 302.0, 287.0, 272.5],
                "close": [307.0, 302.0, 294.0, 290.0],
                "spread": [1.5, -5.0, -8.0, -4.0],
                "Trading_turnover": [30268, 27176, 56989, 71990],
            }
        )
    )


def test_get_datalist(api):
    dataset = "TaiwanExchangeRate"
    data = api.get_datalist(dataset)
    assert data == [
        "AUD",
        "CAD",
        "CHF",
        "CNY",
        "EUR",
        "GBP",
        "HKD",
        "IDR",
        "JPY",
        "KRW",
        "MYR",
        "NZD",
        "PHP",
        "SEK",
        "SGD",
        "THB",
        "USD",
        "VND",
        "ZAR",
    ]


def test_translation(api):
    dataset = "TaiwanStockShareholding"
    data = api.translation(dataset=dataset)
    assert all(
        data
        == pd.DataFrame(
            {
                "name": [
                    "外資及陸資共用法令投資上限比率",
                    "外資尚可投資股數",
                    "全體外資持有股數",
                    "法令投資上限比率",
                    "與前日異動原因(註)",
                    "發行股數",
                    "最近一次上櫃公司申報外資持股異動日期",
                    "證券代號",
                    "證券名稱",
                ],
                "english": [
                    "ChineseInvestmentUpperLimitRatio",
                    "ForeignInvestmentRemainingShares",
                    "ForeignInvestmentShares",
                    "ForeignInvestmentUpperLimitRatio",
                    "note",
                    "NumberOfSharesIssued",
                    "RecentlyDeclareDate",
                    "stock_id",
                    "stock_name",
                ],
            }
        )
    )


@pytest.fixture(scope="module")
def data_loader():
    data_loader = DataLoader(token=FINMIND_API_TOKEN)
    return data_loader


def test_api_login_by_token():
    api = FinMindApi()
    assert api.login_by_token(api_token=FINMIND_API_TOKEN)


def assert_data(data: pd.DataFrame, correct_columns_name: list):
    errors = []
    if not all(data.columns == correct_columns_name):
        errors.append("data columns mismatch")
    if not len(data) > 0:
        errors.append("data is empty")
    assert not errors, "errors :\n    {}".format("\n".join(errors))


def test_taiwan_stock_info(data_loader):
    stock_info = data_loader.taiwan_stock_info()
    assert_data(
        stock_info,
        ["industry_category", "stock_id", "stock_name", "type", "date"],
    )


def test_taiwan_stock_info_with_warrant(data_loader):
    stock_info = data_loader.taiwan_stock_info_with_warrant()
    assert_data(
        stock_info,
        ["industry_category", "stock_id", "stock_name", "type", "date"],
    )
    assert len(stock_info) > 10000


def test_taiwan_stock_active_etf_info(data_loader):
    try:
        stock_info = data_loader.taiwan_stock_active_etf_info()
    except Exception as e:
        pytest.skip(
            "TaiwanStockActiveETFInfo not available on production API yet: "
            f"{e}"
        )
    assert_data(
        stock_info,
        ["date", "stock_id", "stock_name", "category", "type"],
    )


def test_taiwan_securities_trader_info(data_loader):
    securities_trader_info = data_loader.taiwan_securities_trader_info()
    assert_data(
        securities_trader_info,
        [
            "securities_trader_id",
            "securities_trader",
            "date",
            "address",
            "phone",
        ],
    )


def test_taiwan_stock_daily(data_loader):
    stock_price = data_loader.taiwan_stock_daily(
        "2330", "2018-01-01", "2021-03-06"
    )
    assert_data(
        stock_price,
        [
            "date",
            "stock_id",
            "Trading_Volume",
            "Trading_money",
            "open",
            "max",
            "min",
            "close",
            "spread",
            "Trading_turnover",
        ],
    )


def test_taiwan_stock_daily_with_stock_id_list_default_async(data_loader):
    # 傳入 stock_id_list 但不帶 use_async 也要能取到多檔資料，
    # 避免回歸到「sync 分支忽略 list、回傳空 DataFrame」的問題
    stock_id_list = ["2330", "2317", "2454"]
    stock_price = data_loader.taiwan_stock_daily(
        stock_id_list=stock_id_list,
        start_date="2018-01-01",
        end_date="2018-03-06",
    )
    assert_data(
        stock_price,
        [
            "date",
            "stock_id",
            "Trading_Volume",
            "Trading_money",
            "open",
            "max",
            "min",
            "close",
            "spread",
            "Trading_turnover",
        ],
    )
    assert set(stock_price["stock_id"].unique()) == set(stock_id_list)


def test_taiwan_stock_daily_adj(data_loader):
    stock_price = data_loader.taiwan_stock_daily_adj(
        stock_id="2330", start_date="2018-01-01", end_date="2021-03-06"
    )

    assert_data(
        stock_price,
        [
            "date",
            "stock_id",
            "Trading_Volume",
            "Trading_money",
            "open",
            "max",
            "min",
            "close",
            "spread",
            "Trading_turnover",
        ],
    )


def test_taiwan_stock_tick(data_loader):
    data = data_loader.taiwan_stock_tick("2330", "2021-04-01")
    assert_data(
        data, ["date", "stock_id", "deal_price", "volume", "Time", "TickType"]
    )


def test_taiwan_stock_tick_object(data_loader):
    data = data_loader.taiwan_stock_tick(date="2019-01-02", use_object=True)
    assert_data(
        data, ["date", "Time", "stock_id", "deal_price", "volume", "TickType"]
    )


def test_taiwan_stock_kbar_object(data_loader):
    data = data_loader.taiwan_stock_kbar(date="2019-01-02", use_object=True)
    assert_data(
        data,
        [
            "date",
            "minute",
            "stock_id",
            "open",
            "high",
            "low",
            "close",
            "volume",
        ],
    )


def test_taiwan_futures_tick_object(data_loader):
    data = data_loader.taiwan_futures_tick(date="2019-01-02", use_object=True)
    assert_data(
        data, ["date", "futures_id", "contract_date", "price", "volume"]
    )


def test_taiwan_futures_kbar_object(data_loader):
    data = data_loader.taiwan_futures_kbar(date="2024-01-02", use_object=True)
    assert_data(
        data,
        [
            "date",
            "futures_id",
            "contract_date",
            "minute",
            "open",
            "high",
            "low",
            "close",
            "volume",
        ],
    )
    assert data["futures_id"].nunique() > 1


@pytest.mark.parametrize(
    "method, id_name",
    [
        ("taiwan_stock_tick", "stock_id"),
        ("taiwan_stock_kbar", "stock_id"),
        ("taiwan_futures_tick", "futures_id"),
        ("taiwan_futures_kbar", "futures_id"),
        ("taiwan_option_tick", "option_id"),
    ],
)
def test_tick_kbar_without_id_raises(data_loader, method, id_name):
    # 逐筆 / 分K 不帶代號必須在 SDK 端直接擋下, 不可打 API
    # (taiwan_stock_tick 以前會自動展開全部股票逐檔請求)
    with mock.patch.object(data_loader, "get_data") as get_data:
        with mock.patch.object(
            data_loader, "_get_stock_id_list"
        ) as get_stock_id_list:
            with pytest.raises(
                ValueError, match=f"必須指定 {id_name}.*use_object=True"
            ):
                getattr(data_loader, method)(date="2024-01-02")
    get_data.assert_not_called()
    get_stock_id_list.assert_not_called()


def test_taiwan_option_tick_object(data_loader):
    data = data_loader.taiwan_option_tick(date="2019-01-02", use_object=True)
    assert_data(
        data,
        [
            "date",
            "option_id",
            "ExercisePrice",
            "contract_date",
            "PutCall",
            "price",
            "volume",
        ],
    )


def test_taiwan_stock_book_and_trade(data_loader):
    data = data_loader.taiwan_stock_book_and_trade("2021-04-01")
    assert_data(
        data,
        [
            "Time",
            "TotalBuyOrder",
            "TotalBuyVolume",
            "TotalSellOrder",
            "TotalSellVolume",
            "TotalDealOrder",
            "TotalDealVolume",
            "TotalDealMoney",
            "date",
        ],
    )


def test_taiwan_stock_day_trading(data_loader):
    data = data_loader.taiwan_stock_day_trading(
        "2330", "2020-04-02", "2020-04-12"
    )
    assert_data(
        data,
        [
            "stock_id",
            "date",
            "BuyAfterSale",
            "Volume",
            "BuyAmount",
            "SellAmount",
        ],
    )


def test_taiwan_stock_government_bank_buy_sell(data_loader):
    data = data_loader.taiwan_stock_government_bank_buy_sell("2023-01-10")
    assert_data(
        data,
        [
            "date",
            "stock_id",
            "buy_amount",
            "sell_amount",
            "buy",
            "sell",
            "bank_name",
        ],
    )


def test_taiwan_stock_per_pbr(data_loader):
    data = data_loader.taiwan_stock_per_pbr("2330", "2020-04-02")
    assert_data(data, ["date", "stock_id", "dividend_yield", "PER", "PBR"])


def test_taiwan_stock_margin_purchase_short_sale(data_loader):
    data = data_loader.taiwan_stock_margin_purchase_short_sale(
        "2330", "2020-04-02"
    )
    assert_data(
        data,
        [
            "date",
            "stock_id",
            "MarginPurchaseBuy",
            "MarginPurchaseCashRepayment",
            "MarginPurchaseLimit",
            "MarginPurchaseSell",
            "MarginPurchaseTodayBalance",
            "MarginPurchaseYesterdayBalance",
            "Note",
            "OffsetLoanAndShort",
            "ShortSaleBuy",
            "ShortSaleCashRepayment",
            "ShortSaleLimit",
            "ShortSaleSell",
            "ShortSaleTodayBalance",
            "ShortSaleYesterdayBalance",
        ],
    )


def test_taiwan_stock_margin_purchase_short_sale_total(data_loader):
    data = data_loader.taiwan_stock_margin_purchase_short_sale_total(
        "2020-04-02"
    )
    assert_data(
        data,
        [
            "TodayBalance",
            "YesBalance",
            "buy",
            "date",
            "name",
            "Return",
            "sell",
        ],
    )


def test_taiwan_stock_margin_purchase_short_sale_total_tpex_mock():
    # mock API 回應, 不打正式 FinMind API (樣本: 2026-12-10)
    response_data = [
        {
            "TodayBalance": 1905679,
            "YesBalance": 1903331,
            "buy": 43262,
            "date": "2026-12-10",
            "name": "MarginPurchase",
            "Return": 2681,
            "sell": 38233,
        },
        {
            "TodayBalance": 26180,
            "YesBalance": 25732,
            "buy": 2647,
            "date": "2026-12-10",
            "name": "ShortSale",
            "Return": 452,
            "sell": 3547,
        },
        {
            "TodayBalance": 134277793000,
            "YesBalance": 133566904000,
            "buy": 4589784000,
            "date": "2026-12-10",
            "name": "MarginPurchaseMoney",
            "Return": 164102000,
            "sell": 3714793000,
        },
    ]
    response = mock.Mock()
    response.json.return_value = {
        "msg": "success",
        "status": 200,
        "data": response_data,
    }
    data_loader = DataLoader()
    with mock.patch(
        "FinMind.data.finmind_api.request_get", return_value=response
    ) as request_get:
        data = data_loader.taiwan_stock_margin_purchase_short_sale_total_tpex(
            start_date="2026-12-10", end_date="2026-12-10"
        )
    request_get.assert_called_once()
    params = request_get.call_args.kwargs["params"]
    assert params["dataset"] == "TaiwanStockTotalMarginPurchaseShortSaleTPEx"
    assert params["start_date"] == "2026-12-10"
    assert params["end_date"] == "2026-12-10"
    assert request_get.call_args.args[1].endswith("/v4/data")
    assert_data(
        data,
        [
            "TodayBalance",
            "YesBalance",
            "buy",
            "date",
            "name",
            "Return",
            "sell",
        ],
    )
    assert data["name"].tolist() == [
        "MarginPurchase",
        "ShortSale",
        "MarginPurchaseMoney",
    ]
    margin = data[data["name"] == "MarginPurchase"].iloc[0]
    assert margin["buy"] == 43262
    assert margin["TodayBalance"] == 1905679
    money = data[data["name"] == "MarginPurchaseMoney"].iloc[0]
    assert money["TodayBalance"] == 134277793000


def test_taiwan_stock_institutional_investors(data_loader):
    data = data_loader.taiwan_stock_institutional_investors(
        "2330", "2020-04-02"
    )
    assert_data(data, ["date", "stock_id", "buy", "name", "sell"])


def test_taiwan_stock_institutional_investors_wide(data_loader):
    data = data_loader.taiwan_stock_institutional_investors_wide(
        stock_id="2330",
        start_date="2020-04-01",
        end_date="2020-04-12",
    )
    assert_data(
        data,
        [
            "date",
            "stock_id",
            "Foreign_Investor_buy",
            "Foreign_Investor_sell",
            "Foreign_Dealer_Self_buy",
            "Foreign_Dealer_Self_sell",
            "Investment_Trust_buy",
            "Investment_Trust_sell",
            "Dealer_buy",
            "Dealer_sell",
            "Dealer_self_buy",
            "Dealer_self_sell",
            "Dealer_Hedging_buy",
            "Dealer_Hedging_sell",
        ],
    )


def test_taiwan_stock_institutional_investors_total(data_loader):
    data = data_loader.taiwan_stock_institutional_investors_total("2020-04-02")
    assert_data(data, ["buy", "date", "name", "sell"])


def test_taiwan_stock_institutional_investors_total_tpex_mock():
    # mock HTTP 回應, 不打真 FinMind API
    response = mock.Mock()
    response.json.return_value = {
        "msg": "success",
        "status": 200,
        "data": [
            {
                "name": "Foreign_Investor",
                "buy": 50408348730,
                "sell": 49130747676,
                "date": "2026-12-10",
            },
            {
                "name": "Investment_Trust",
                "buy": 4936621360,
                "sell": 2905620957,
                "date": "2026-12-10",
            },
            {
                "name": "total",
                "buy": 60195422296,
                "sell": 56323679596,
                "date": "2026-12-10",
            },
        ],
    }
    loader = DataLoader()
    with mock.patch(
        "FinMind.data.finmind_api.request_get", return_value=response
    ) as request_get:
        data = loader.taiwan_stock_institutional_investors_total_tpex(
            start_date="2026-12-10", end_date="2026-12-10", timeout=30
        )
    request_get.assert_called_once()
    params = request_get.call_args.kwargs["params"]
    assert params["dataset"] == "TaiwanStockTotalInstitutionalInvestorsTPEx"
    assert params["start_date"] == "2026-12-10"
    assert params["end_date"] == "2026-12-10"
    assert request_get.call_args.kwargs["timeout"] == 30
    assert_data(data, ["name", "buy", "sell", "date"])
    assert len(data) == 3
    assert data.loc[data["name"] == "total", "buy"].iloc[0] == 60195422296


def test_taiwan_stock_shareholding(data_loader):
    data = data_loader.taiwan_stock_shareholding("2330", "2020-04-02")
    assert_data(
        data,
        [
            "date",
            "stock_id",
            "stock_name",
            "InternationalCode",
            "ForeignInvestmentRemainingShares",
            "ForeignInvestmentShares",
            "ForeignInvestmentRemainRatio",
            "ForeignInvestmentSharesRatio",
            "ForeignInvestmentUpperLimitRatio",
            "ChineseInvestmentUpperLimitRatio",
            "NumberOfSharesIssued",
            "RecentlyDeclareDate",
            "note",
        ],
    )


def test_taiwan_stock_securities_lending(data_loader):
    data = data_loader.taiwan_stock_securities_lending("2330", "2020-04-02")
    assert_data(
        data,
        [
            "date",
            "stock_id",
            "transaction_type",
            "volume",
            "fee_rate",
            "close",
            "original_return_date",
            "original_lending_period",
        ],
    )


def test_taiwan_stock_financial_statement_date(data_loader):
    data = data_loader.taiwan_stock_financial_statement(
        stock_id="2330", start_date="2020-01-01", end_date="2021-04-01"
    )
    assert_data(
        data,
        ["date", "stock_id", "type", "value", "origin_name"],
    )


def test_taiwan_stock_financial_statement_date_no_end_date(data_loader):
    data = data_loader.taiwan_stock_financial_statement(
        stock_id="2330", start_date="2020-01-01"
    )
    assert_data(
        data,
        ["date", "stock_id", "type", "value", "origin_name"],
    )


def test_taiwan_stock_financial_statement_quarter(data_loader):
    data = data_loader.taiwan_stock_financial_statement(
        stock_id="2330", start_date="2020-Q1", end_date="2021-Q1"
    )
    assert_data(
        data,
        ["date", "stock_id", "type", "value", "origin_name"],
    )


def test_taiwan_stock_balance_sheet_date(data_loader):
    data = data_loader.taiwan_stock_balance_sheet(
        stock_id="2330", start_date="2020-01-01", end_date="2021-04-01"
    )
    assert_data(
        data,
        ["date", "stock_id", "type", "value", "origin_name"],
    )


def test_taiwan_stock_balance_sheet_date_no_end_date(data_loader):
    data = data_loader.taiwan_stock_balance_sheet(
        stock_id="2330", start_date="2020-01-01"
    )
    assert_data(
        data,
        ["date", "stock_id", "type", "value", "origin_name"],
    )


def test_taiwan_stock_balance_sheet_quarter(data_loader):
    data = data_loader.taiwan_stock_balance_sheet(
        stock_id="2330", start_date="2020-Q1", end_date="2021-Q1"
    )
    assert_data(
        data,
        ["date", "stock_id", "type", "value", "origin_name"],
    )


def test_taiwan_stock_cash_flows_statement_date(data_loader):
    data = data_loader.taiwan_stock_cash_flows_statement(
        stock_id="2330", start_date="2020-01-01", end_date="2021-04-01"
    )
    assert_data(
        data,
        ["date", "stock_id", "type", "value", "origin_name"],
    )


def test_taiwan_stock_cash_flows_statement_date_no_date(data_loader):
    data = data_loader.taiwan_stock_cash_flows_statement(
        stock_id="2330", start_date="2020-01-01"
    )
    assert_data(
        data,
        ["date", "stock_id", "type", "value", "origin_name"],
    )


def test_taiwan_stock_cash_flows_statement_quarter(data_loader):
    data = data_loader.taiwan_stock_cash_flows_statement(
        stock_id="2330", start_date="2020-Q1", end_date="2021-Q1"
    )
    assert_data(
        data,
        ["date", "stock_id", "type", "value", "origin_name"],
    )


@pytest.mark.parametrize(
    "quarter, report_category",
    [(1, "financial_report"), (4, "financial_report"), (4, "annual_report")],
)
def test_taiwan_stock_financial_report_file_download_mock(
    data_loader, quarter, report_category
):
    # 下載走 storage_objects，帶齊 dataset / data_id / year / quarter /
    # report_category，回傳 download_storage_object 下載到的 bytes
    with mock.patch(
        "FinMind.data.finmind_api.download_storage_object",
        return_value=b"%PDF-1.4 fake",
    ) as download:
        content = data_loader.taiwan_stock_financial_report_file_download(
            stock_id="2330",
            year=2025,
            quarter=quarter,
            report_category=report_category,
            timeout=30,
        )
    assert content == b"%PDF-1.4 fake"
    assert isinstance(content, bytes)
    download.assert_called_once()
    assert download.call_args.args[1].endswith("/v4/storage_objects")
    assert download.call_args.kwargs["params"] == {
        "dataset": "TaiwanStockFinancialReportFile",
        "data_id": "2330",
        "year": 2025,
        "quarter": quarter,
        "report_category": report_category,
    }
    assert download.call_args.kwargs["timeout"] == 30


def test_taiwan_stock_financial_report_file_download_follow_redirect_mock(
    data_loader,
):
    # storage_objects 回 307，跟隨轉址下載檔案內容（下載網址不帶 session 的
    # Authorization header）
    redirect = mock.Mock(status_code=307, headers={"Location": "https://dl"})
    file_response = mock.MagicMock(
        status_code=200,
        headers={"Content-Length": "8"},
    )
    file_response.__enter__.return_value = file_response
    file_response.iter_content.return_value = [b"%PDF-", b"1.4"]
    with mock.patch.object(
        data_loader._FinMindApi__session, "get", return_value=redirect
    ) as session_get, mock.patch(
        "FinMind.utility.request.requests.get", return_value=file_response
    ) as object_get:
        content = data_loader.taiwan_stock_financial_report_file_download(
            stock_id="2330",
            year=2025,
            quarter=4,
            report_category="annual_report",
        )
    assert content == b"%PDF-1.4"
    assert session_get.call_args.args[0].endswith("/v4/storage_objects")
    assert session_get.call_args.kwargs["params"]["report_category"] == (
        "annual_report"
    )
    assert session_get.call_args.kwargs["allow_redirects"] is False
    assert object_get.call_args.args[0] == "https://dl"


def test_taiwan_stock_financial_report_file_download_not_found_mock(
    data_loader,
):
    # 該期沒有檔案：storage_objects 回 404，SDK 不重試、直接丟 Exception
    not_found = mock.Mock(status_code=404, text='{"msg": "not found"}')
    with mock.patch.object(
        data_loader._FinMindApi__session, "get", return_value=not_found
    ) as session_get:
        with pytest.raises(Exception, match="Final response status: 404"):
            data_loader.taiwan_stock_financial_report_file_download(
                stock_id="2330",
                year=2013,
                quarter=1,
                report_category="financial_report",
            )
    session_get.assert_called_once()


@pytest.mark.parametrize(
    "quarter, report_category, match",
    [
        (0, "financial_report", "quarter"),
        (5, "financial_report", "quarter"),
        (True, "financial_report", "quarter"),
        (1, "annual_report", "annual_report"),
        (2, "annual_report", "annual_report"),
        (3, "annual_report", "annual_report"),
        (4, "balance_sheet", "report_category"),
        (4, "", "report_category"),
        (4, None, "report_category"),
    ],
)
def test_taiwan_stock_financial_report_file_download_invalid(
    data_loader, quarter, report_category, match
):
    # 參數不合法時 SDK 端直接丟 ValueError，不打 API
    with mock.patch(
        "FinMind.data.finmind_api.download_storage_object"
    ) as download:
        with pytest.raises(ValueError, match=match):
            data_loader.taiwan_stock_financial_report_file_download(
                stock_id="2330",
                year=2025,
                quarter=quarter,
                report_category=report_category,
            )
    download.assert_not_called()


def test_taiwan_stock_financial_report_file_download(data_loader):
    # 打正式 API：需 Sponsor Pro token，且正式 API 需已上線
    # storage_objects 的 TaiwanStockFinancialReportFile 下載；
    # 尚未上線（目前回 422，dataset 不在可接受清單）或權限不足時先跳過
    try:
        content = data_loader.taiwan_stock_financial_report_file_download(
            stock_id="2330",
            year=2024,
            quarter=4,
            report_category="financial_report",
        )
    except Exception as error_msg:
        pytest.skip(f"TaiwanStockFinancialReportFile 下載無法取得：{error_msg}")
    assert isinstance(content, bytes)
    assert content.startswith(b"%PDF")


def test_taiwan_stock_month_revenue_date(data_loader):
    data = data_loader.taiwan_stock_month_revenue(
        stock_id="2330", start_date="2020-01-01", end_date="2021-06-01"
    )
    assert_data(
        data,
        [
            "date",
            "stock_id",
            "country",
            "revenue",
            "revenue_month",
            "revenue_year",
            "create_time",
        ],
    )


def test_taiwan_stock_month_revenue_date_no_date(data_loader):
    data = data_loader.taiwan_stock_month_revenue(
        stock_id="2330", start_date="2020-01-01"
    )
    assert_data(
        data,
        [
            "date",
            "stock_id",
            "country",
            "revenue",
            "revenue_month",
            "revenue_year",
            "create_time",
        ],
    )


def test_taiwan_stock_month_revenue_month(data_loader):
    data = data_loader.taiwan_stock_month_revenue(
        stock_id="2330", start_date="2020-1M", end_date="2021-1M"
    )
    assert_data(
        data,
        [
            "date",
            "stock_id",
            "country",
            "revenue",
            "revenue_month",
            "revenue_year",
            "create_time",
        ],
    )


def test_taiwan_stock_total_return_index(data_loader):
    data = data_loader.taiwan_stock_total_return_index(
        index_id="TAIEX", start_date="2020-01-01", end_date="2021-01-01"
    )
    assert_data(
        data,
        [
            "price",
            "index_id",
            "date",
        ],
    )


def test_taiwan_stock_market_value_weight(data_loader):
    data = data_loader.taiwan_stock_market_value_weight(
        stock_id="2330", start_date="2024-01-01", end_date="2025-01-01"
    )
    assert_data(
        data,
        [
            "rank",
            "stock_id",
            "stock_name",
            "weight_per",
            "date",
            "type",
        ],
    )


def test_taiwan_option_institutional_investors(data_loader):
    data = data_loader.taiwan_option_institutional_investors(
        option_id="TXO", start_date="2019-04-03", end_date="2019-04-04"
    )
    assert_data(
        data,
        [
            "option_id",
            "date",
            "call_put",
            "institutional_investors",
            "long_deal_volume",
            "long_deal_amount",
            "short_deal_volume",
            "short_deal_amount",
            "long_open_interest_balance_volume",
            "long_open_interest_balance_amount",
            "short_open_interest_balance_volume",
            "short_open_interest_balance_amount",
        ],
    )


def test_taiwan_futures_institutional_investors(data_loader):
    data = data_loader.taiwan_futures_institutional_investors(
        futures_id="TX", start_date="2019-04-03", end_date="2019-04-04"
    )
    assert_data(
        data,
        [
            "futures_id",
            "date",
            "institutional_investors",
            "long_deal_volume",
            "long_deal_amount",
            "short_deal_volume",
            "short_deal_amount",
            "long_open_interest_balance_volume",
            "long_open_interest_balance_amount",
            "short_open_interest_balance_volume",
            "short_open_interest_balance_amount",
        ],
    )


def test_taiwan_option_institutional_investors_after_hours(data_loader):
    data = data_loader.taiwan_option_institutional_investors_after_hours(
        option_id="TXO", start_date="2021-10-12", end_date="2021-11-12"
    )
    assert_data(
        data,
        [
            "option_id",
            "date",
            "call_put",
            "institutional_investors",
            "long_deal_volume",
            "long_deal_amount",
            "short_deal_volume",
            "short_deal_amount",
        ],
    )


def test_taiwan_futures_institutional_investors_after_hours(data_loader):
    data = data_loader.taiwan_futures_institutional_investors_after_hours(
        futures_id="TX", start_date="2021-10-12", end_date="2021-11-12"
    )
    assert_data(
        data,
        [
            "futures_id",
            "date",
            "institutional_investors",
            "long_deal_volume",
            "long_deal_amount",
            "short_deal_volume",
            "short_deal_amount",
        ],
    )


def test_taiwan_stock_capital_reduction_reference_price(data_loader):
    data = data_loader.taiwan_stock_capital_reduction_reference_price(
        stock_id="2327", start_date="2000-01-01", end_date="2021-04-01"
    )
    assert_data(
        data,
        [
            "date",
            "stock_id",
            "ClosingPriceonTheLastTradingDay",
            "PostReductionReferencePrice",
            "LimitUp",
            "LimitDown",
            "OpeningReferencePrice",
            "ExrightReferencePrice",
            "ReasonforCapitalReduction",
        ],
    )


def test_taiwan_stock_market_value(data_loader):
    data = data_loader.taiwan_stock_market_value(
        stock_id="2330", start_date="2000-01-01", end_date="2023-06-01"
    )
    assert_data(
        data,
        [
            "date",
            "stock_id",
            "market_value",
        ],
    )


def test_taiwan_stock_10year(data_loader):
    data = data_loader.taiwan_stock_10year(
        stock_id="2330", start_date="2000-01-01", end_date="2023-06-01"
    )
    assert_data(
        data,
        [
            "date",
            "stock_id",
            "close",
        ],
    )


def test_taiwan_stock_weekly(data_loader):
    data = data_loader.taiwan_stock_weekly(
        stock_id="2330", start_date="2000-01-01", end_date="2023-06-01"
    )
    assert_data(
        data,
        [
            "stock_id",
            "yweek",
            "max",
            "min",
            "trading_volume",
            "trading_money",
            "trading_turnover",
            "date",
            "close",
            "open",
            "spread",
        ],
    )


def test_taiwan_stock_monthly(data_loader):
    data = data_loader.taiwan_stock_monthly(
        stock_id="2330", start_date="2000-01-01", end_date="2023-06-01"
    )
    assert_data(
        data,
        [
            "stock_id",
            "ymonth",
            "max",
            "min",
            "trading_volume",
            "trading_money",
            "trading_turnover",
            "date",
            "close",
            "open",
            "spread",
        ],
    )


def test_taiwan_stock_kbar(data_loader):
    data = data_loader.taiwan_stock_kbar(stock_id="2330", date="2023-01-05")
    assert_data(
        data,
        [
            "date",
            "minute",
            "stock_id",
            "open",
            "high",
            "low",
            "close",
            "volume",
        ],
    )


def test_taiwan_stock_kbar_taiex(data_loader):
    data = data_loader.taiwan_stock_kbar(stock_id="TAIEX", date="2023-01-05")
    assert_data(
        data,
        [
            "date",
            "minute",
            "stock_id",
            "open",
            "high",
            "low",
            "close",
            "volume",
        ],
    )
    # 加權指數每個交易日固定 271 筆, 涵蓋 09:00:00 ~ 13:30:00
    assert len(data) == 271
    assert data["minute"].min() == "09:00:00"
    assert data["minute"].max() == "13:30:00"
    # 指數沒有成交量
    assert (data["volume"] == 0).all()


def test_taiwan_futures_kbar(data_loader):
    data = data_loader.taiwan_futures_kbar(
        futures_id="TX",
        date="2023-09-13",
    )
    assert_data(
        data,
        [
            "date",
            "futures_id",
            "contract_date",
            "minute",
            "open",
            "high",
            "low",
            "close",
            "volume",
        ],
    )


def test_taiwan_stock_kbar_async(data_loader):
    date = "2025-05-09"
    taiwan_stock_price_df = data_loader.taiwan_stock_daily(start_date=date)
    # 只拿取當天交易量大於 0 的股票
    taiwan_stock_price_df = taiwan_stock_price_df[
        ["stock_id", "Trading_Volume"]
    ]
    taiwan_stock_price_df = taiwan_stock_price_df[
        taiwan_stock_price_df["Trading_Volume"] > 0
    ]
    # 拿取當天上市櫃，industry_category 非大盤, index, 所有證券的股票 ID
    # 因為這些股票沒有分點
    stock_info_df = data_loader.taiwan_stock_info()
    stock_info = stock_info_df[stock_info_df["type"].isin(["twse", "tpex"])]
    cate_mask = stock_info["industry_category"].isin(
        ["大盤", "Index", "所有證券"]
    )
    id_mask = stock_info["stock_id"].isin(["TAIEX", "TPEx"])
    stock_info = stock_info[~(cate_mask | id_mask)]
    stock_info = stock_info.merge(
        taiwan_stock_price_df, how="inner", on=["stock_id"]
    )
    stock_info = stock_info[~stock_info["stock_id"].isin(taiwan_stock_price_df)]
    stock_id_list = list(set(stock_info["stock_id"].values))[:30]
    start = datetime.datetime.now()
    df = data_loader.taiwan_stock_kbar(
        stock_id_list=stock_id_list,
        date=date,
        use_async=True,
    )
    cost = datetime.datetime.now() - start
    print(cost)
    # 0:01:05.227280
    assert len(df) > 300
    assert len(df["stock_id"].unique()) > 1


def test_taiwan_stock_tick_async(data_loader):
    date = "2025-05-09"
    taiwan_stock_price_df = data_loader.taiwan_stock_daily(start_date=date)
    # 只拿取當天交易量大於 0 的股票
    taiwan_stock_price_df = taiwan_stock_price_df[
        ["stock_id", "Trading_Volume"]
    ]
    taiwan_stock_price_df = taiwan_stock_price_df[
        taiwan_stock_price_df["Trading_Volume"] > 0
    ]
    # 拿取當天上市櫃，industry_category 非大盤, index, 所有證券的股票 ID
    # 因為這些股票沒有分點
    stock_info_df = data_loader.taiwan_stock_info()
    stock_info = stock_info_df[stock_info_df["type"].isin(["twse", "tpex"])]
    cate_mask = stock_info["industry_category"].isin(
        ["大盤", "Index", "所有證券"]
    )
    id_mask = stock_info["stock_id"].isin(["TAIEX", "TPEx"])
    stock_info = stock_info[~(cate_mask | id_mask)]
    stock_info = stock_info.merge(
        taiwan_stock_price_df, how="inner", on=["stock_id"]
    )
    stock_info = stock_info[~stock_info["stock_id"].isin(taiwan_stock_price_df)]
    stock_id_list = list(set(stock_info["stock_id"].values))[:5]
    # for test
    stock_id_list += ["2330"]
    start = datetime.datetime.now()
    df = data_loader.taiwan_stock_tick(
        stock_id_list=stock_id_list,
        date=date,
        use_async=True,
    )
    cost = datetime.datetime.now() - start
    print(cost)
    # 0:01:05.227280
    assert len(df) > 5000
    assert len(df["stock_id"].unique()) > 1


def test_taiwan_stock_delisting(data_loader):
    data = data_loader.taiwan_stock_delisting(stock_id="1230")
    assert_data(
        data,
        [
            "date",
            "stock_id",
            "stock_name",
            "market",
            "reason",
            "transfer_date",
            "date_source",
        ],
    )


def test_taiwan_total_exchange_margin_maintenance(data_loader):
    data = data_loader.taiwan_total_exchange_margin_maintenance(
        start_date="2024-01-01", end_date="2024-01-20"
    )
    assert_data(
        data,
        [
            "date",
            "TotalExchangeMarginMaintenance",
        ],
    )


def test_taiwan_stock_margin_maintenance(data_loader):
    try:
        df = data_loader.taiwan_stock_margin_maintenance(
            stock_id="2330",
            start_date="2024-01-02",
            end_date="2024-01-31",
        )
    except Exception as error_msg:
        # 新資料集：正式 API 尚未部署 enum 前會回 dataset 不合法；
        # 另本資料集為 Sponsor only，非 Sponsor token 會被拒絕；皆先跳過
        pytest.skip(f"TaiwanStockMarginMaintenance 尚未部署：{error_msg}")
    if len(df) == 0:
        pytest.skip("TaiwanStockMarginMaintenance 尚未 backfill")
    assert_data(
        df,
        [
            "date",
            "stock_id",
            "margin_balance",
            "margin_cost",
            "margin_ratio",
            "margin_maintenance",
        ],
    )
    # 融資維持率為百分比值，且融資餘額為正
    assert (df["margin_maintenance"] > 0).all()
    assert (df["margin_balance"] >= 0).all()
    assert set(df["margin_ratio"].unique()) <= {0.5, 0.6}


def test_us_stock_info(data_loader):
    data = data_loader.us_stock_info()
    assert_data(
        data,
        [
            "date",
            "stock_id",
            "Country",
            "IPOYear",
            "MarketCap",
            "Subsector",
            "stock_name",
        ],
    )


def test_us_stock_price(data_loader):
    data = data_loader.us_stock_price(
        stock_id="VOO", start_date="2023-01-01", end_date="2023-01-31"
    )
    assert_data(
        data,
        [
            "date",
            "stock_id",
            "Adj_Close",
            "Close",
            "High",
            "Low",
            "Open",
            "Volume",
        ],
    )


def test_taiwan_stock_convertible_bond_info(data_loader):
    df = data_loader.taiwan_stock_convertible_bond_info()
    assert_data(
        df,
        [
            "cb_id",
            "cb_name",
            "InitialDateOfConversion",
            "DueDateOfConversion",
            "IssuanceAmount",
        ],
    )


def test_taiwan_stock_convertible_bond_daily(data_loader):
    df = data_loader.taiwan_stock_convertible_bond_daily(
        cb_id="15131",
        start_date="2020-04-01",
        end_date="2020-04-10",
    )
    assert_data(
        df,
        [
            "cb_id",
            "cb_name",
            "transaction_type",
            "close",
            "change",
            "open",
            "max",
            "min",
            "no_of_transactions",
            "unit",
            "trading_value",
            "avg_price",
            "next_ref_price",
            "next_max_limit",
            "next_min_limit",
            "date",
        ],
    )


def test_taiwan_stock_convertible_bond_institutional_investors(data_loader):
    df = data_loader.taiwan_stock_convertible_bond_institutional_investors(
        cb_id="15131",
        start_date="2020-04-01",
        end_date="2020-04-10",
    )
    assert_data(
        df,
        [
            "Foreign_Investor_Buy",
            "Foreign_Investor_Sell",
            "Foreign_Investor_Overbuy",
            "Investment_Trust_Buy",
            "Investment_Trust_Sell",
            "Investment_Trust_Overbuy",
            "Dealer_self_Buy",
            "Dealer_self_Sell",
            "Dealer_self_Overbuy",
            "Total_Overbuy",
            "cb_id",
            "cb_name",
            "date",
        ],
    )


def test_taiwan_stock_convertible_bond_daily_overview(data_loader):
    df = data_loader.taiwan_stock_convertible_bond_daily_overview(
        cb_id="15131",
        start_date="2020-04-01",
        end_date="2020-04-10",
    )
    assert_data(
        df,
        [
            "cb_id",
            "cb_name",
            "date",
            "InitialDateOfConversion",
            "DueDateOfConversion",
            "InitialDateOfStopConversion",
            "DueDateOfStopConversion",
            "ConversionPrice",
            "NextEffectiveDateOfConversionPrice",
            "LatestInitialDateOfPut",
            "LatestDueDateOfPut",
            "LatestPutPrice",
            "InitialDateOfEarlyRedemption",
            "DueDateOfEarlyRedemption",
            "EarlyRedemptionPrice",
            "DateOfDelisted",
            "IssuanceAmount",
            "OutstandingAmount",
            "ReferencePrice",
            "PriceOfUnderlyingStock",
            "InitialDateOfSuspension",
            "DueDateOfSuspension",
            "CouponRate",
        ],
    )


def test_taiwan_stock_margin_short_sale_suspension(data_loader):
    df = data_loader.taiwan_stock_margin_short_sale_suspension(
        stock_id="2330",
        start_date="2020-04-01",
        end_date="2020-04-10",
    )
    assert_data(
        df,
        [
            "stock_id",
            "date",
            "end_date",
            "reason",
        ],
    )


def test_taiwan_stock_trading_daily_report_secid_agg(data_loader):
    df = data_loader.taiwan_stock_trading_daily_report_secid_agg(
        stock_id="2330",
        securities_trader_id="1020",
        start_date="2024-07-30",
        end_date="2024-07-31",
    )
    assert_data(
        df,
        [
            "securities_trader",
            "securities_trader_id",
            "stock_id",
            "date",
            "buy_volume",
            "sell_volume",
            "buy_price",
            "sell_price",
        ],
    )


def test_taiwan_stock_trading_daily_report_secid_agg_object_mock(data_loader):
    # use_object=True 走 get_object 下載 start_date 整日檔,
    # 忽略 stock_id / securities_trader_id / end_date, 不打一般 API
    expected = pd.DataFrame({"stock_id": ["2330"]})
    with mock.patch.object(
        data_loader, "get_object", return_value=expected
    ) as get_object:
        with mock.patch.object(data_loader, "get_data") as get_data:
            df = data_loader.taiwan_stock_trading_daily_report_secid_agg(
                stock_id="2330",
                securities_trader_id="1020",
                start_date="2024-07-01",
                end_date="2024-07-31",
                timeout=30,
                use_object=True,
            )
    get_object.assert_called_once_with(
        dataset="TaiwanStockTradingDailyReportSecIdAgg",
        date="2024-07-01",
        timeout=30,
    )
    get_data.assert_not_called()
    assert df is expected


def test_taiwan_stock_trading_daily_report_secid_agg_default_mock(data_loader):
    # use_object 預設 False, 行為與原本相同: 走 get_data, 不呼叫 get_object
    with mock.patch.object(data_loader, "get_object") as get_object:
        with mock.patch.object(
            data_loader, "get_data", return_value=pd.DataFrame()
        ) as get_data:
            data_loader.taiwan_stock_trading_daily_report_secid_agg(
                "2330", "1020", "2024-07-30", "2024-07-31", 30
            )
    get_object.assert_not_called()
    get_data.assert_called_once_with(
        dataset="TaiwanStockTradingDailyReportSecIdAgg",
        data_id="2330",
        securities_trader_id="1020",
        start_date="2024-07-30",
        end_date="2024-07-31",
        timeout=30,
    )


def test_taiwan_stock_trading_daily_report_secid_agg_object(data_loader):
    df = data_loader.taiwan_stock_trading_daily_report_secid_agg(
        start_date="2024-07-01",
        use_object=True,
    )
    assert_data(
        df,
        [
            "securities_trader",
            "securities_trader_id",
            "stock_id",
            "date",
            "buy_volume",
            "sell_volume",
            "buy_price",
            "sell_price",
        ],
    )
    assert df["stock_id"].nunique() > 1


def test_taiwan_stock_trading_daily_report(data_loader):
    df = data_loader.taiwan_stock_trading_daily_report(
        stock_id="2330",
        securities_trader_id="1020",
        date="2024-07-30",
    )
    assert_data(
        df,
        [
            "securities_trader",
            "price",
            "buy",
            "sell",
            "securities_trader_id",
            "stock_id",
            "date",
        ],
    )


def test_taiwan_stock_trading_daily_report_use_async(data_loader):
    df = data_loader.taiwan_stock_trading_daily_report(
        securities_trader_id="1020",
        date="2024-07-30",
        use_async=True,
    )
    assert_data(
        df,
        [
            "securities_trader",
            "price",
            "buy",
            "sell",
            "securities_trader_id",
            "stock_id",
            "date",
        ],
    )


def test_taiwan_stock_trading_daily_report_object(data_loader):
    df = data_loader.taiwan_stock_trading_daily_report(
        date="2024-07-30",
        use_object=True,
    )
    assert_data(
        df,
        [
            "securities_trader",
            "price",
            "buy",
            "sell",
            "securities_trader_id",
            "stock_id",
            "date",
        ],
    )


def test_taiwan_stock_warrant_trading_daily_report(data_loader):
    df = data_loader.taiwan_stock_warrant_trading_daily_report(
        securities_trader_id="1020",
        date="2024-07-30",
    )
    assert_data(
        df,
        [
            "securities_trader",
            "price",
            "buy",
            "sell",
            "securities_trader_id",
            "stock_id",
            "date",
        ],
    )


@pytest.mark.skip(
    reason="權證 storage 整日物件為新上線、僅每日往後產，prod 尚無已上傳物件，"
    "待 daily DAG 產檔後再啟用"
)
def test_taiwan_stock_warrant_trading_daily_report_object(data_loader):
    df = data_loader.taiwan_stock_warrant_trading_daily_report(
        date="2024-07-30",
        use_object=True,
    )
    assert_data(
        df,
        [
            "securities_trader",
            "price",
            "buy",
            "sell",
            "securities_trader_id",
            "stock_id",
            "date",
        ],
    )


def test_taiwan_stock_trading_daily_report_async(data_loader):
    date = "2025-05-09"
    taiwan_stock_price_df = data_loader.taiwan_stock_daily(start_date=date)
    # 只拿取當天交易量大於 0 的股票
    taiwan_stock_price_df = taiwan_stock_price_df[
        ["stock_id", "Trading_Volume"]
    ]
    taiwan_stock_price_df = taiwan_stock_price_df[
        taiwan_stock_price_df["Trading_Volume"] > 0
    ]
    # 拿取當天上市櫃，industry_category 非大盤, index, 所有證券的股票 ID
    # 因為這些股票沒有分點
    stock_info_df = data_loader.taiwan_stock_info()
    stock_info = stock_info_df[stock_info_df["type"].isin(["twse", "tpex"])]
    cate_mask = stock_info["industry_category"].isin(
        ["大盤", "Index", "所有證券"]
    )
    id_mask = stock_info["stock_id"].isin(["TAIEX", "TPEx"])
    stock_info = stock_info[~(cate_mask | id_mask)]
    stock_info = stock_info.merge(
        taiwan_stock_price_df, how="inner", on=["stock_id"]
    )
    stock_info = stock_info[
        ~stock_info["stock_id"].isin(taiwan_stock_price_df)
    ].head(100)
    stock_id_list = list(set(stock_info["stock_id"].values))[:100]
    logger.info(f"len: {len(stock_id_list)}")  # 2176
    start = datetime.datetime.now()
    df = data_loader.taiwan_stock_trading_daily_report(
        stock_id_list=stock_id_list,
        date=date,
        use_async=True,
    )
    cost = datetime.datetime.now() - start
    print(cost)
    # 0:08:22.485726
    assert len(df) > 500
    assert len(df["stock_id"].unique()) > 1


def test_taiwan_futures_open_interest_large_traders(data_loader):
    df = data_loader.taiwan_futures_open_interest_large_traders(
        futures_id="TJF",
        start_date="2024-09-01",
        end_date="2024-09-02",
    )
    assert_data(
        df,
        [
            "name",
            "contract_type",
            "buy_top5_trader_open_interest",
            "buy_top5_trader_open_interest_per",
            "buy_top10_trader_open_interest",
            "buy_top10_trader_open_interest_per",
            "sell_top5_trader_open_interest",
            "sell_top5_trader_open_interest_per",
            "sell_top10_trader_open_interest",
            "sell_top10_trader_open_interest_per",
            "market_open_interest",
            "buy_top5_specific_open_interest",
            "buy_top5_specific_open_interest_per",
            "buy_top10_specific_open_interest",
            "buy_top10_specific_open_interest_per",
            "sell_top5_specific_open_interest",
            "sell_top5_specific_open_interest_per",
            "sell_top10_specific_open_interest",
            "sell_top10_specific_open_interest_per",
            "date",
            "futures_id",
        ],
    )


def test_taiwan_option_open_interest_large_traders(data_loader):
    df = data_loader.taiwan_option_open_interest_large_traders(
        option_id="CA",
        start_date="2024-09-01",
        end_date="2024-09-02",
    )
    assert_data(
        df,
        [
            "contract_type",
            "buy_top5_trader_open_interest",
            "buy_top5_trader_open_interest_per",
            "buy_top10_trader_open_interest",
            "buy_top10_trader_open_interest_per",
            "sell_top5_trader_open_interest",
            "sell_top5_trader_open_interest_per",
            "sell_top10_trader_open_interest",
            "sell_top10_trader_open_interest_per",
            "market_open_interest",
            "buy_top5_specific_open_interest",
            "buy_top5_specific_open_interest_per",
            "buy_top10_specific_open_interest",
            "buy_top10_specific_open_interest_per",
            "sell_top5_specific_open_interest",
            "sell_top5_specific_open_interest_per",
            "sell_top10_specific_open_interest",
            "sell_top10_specific_open_interest_per",
            "date",
            "put_call",
            "name",
            "option_id",
        ],
    )


def test_taiwan_business_indicator(data_loader):
    df = data_loader.taiwan_business_indicator(
        start_date="2024-04-01",
        end_date="2024-12-01",
    )
    assert_data(
        df,
        [
            "date",
            "leading",
            "leading_notrend",
            "coincident",
            "coincident_notrend",
            "lagging",
            "lagging_notrend",
            "monitoring",
            "monitoring_color",
        ],
    )


INTEREST_RATE_ROWS = [
    {
        "date": "2026-11-30",
        "rate_type": "TimeDeposit",
        "institution": "第一銀行",
        "tenor": "1Y",
        "rate_method": "fixed",
        "annual_rate": 1.7,
    },
    {
        "date": "2026-11-30",
        "rate_type": "InterbankCall",
        "institution": "市場",
        "tenor": "ALL",
        "rate_method": "",
        "annual_rate": 0.812,
    },
]


@pytest.mark.parametrize(
    "rate_type, rows",
    [
        ("TimeDeposit", INTEREST_RATE_ROWS[:1]),
        # 不帶利率種類: 回傳日期區間內全部種類
        ("", INTEREST_RATE_ROWS),
    ],
)
def test_taiwan_interest_rate_mock(rate_type, rows):
    # mock HTTP 回應, 不打真 FinMind API
    response = mock.Mock()
    response.json.return_value = {"msg": "success", "status": 200, "data": rows}
    loader = DataLoader()
    with mock.patch(
        "FinMind.data.finmind_api.request_get", return_value=response
    ) as request_get:
        data = loader.taiwan_interest_rate(
            rate_type=rate_type,
            start_date="2026-11-01",
            end_date="2026-11-30",
            timeout=30,
        )
    request_get.assert_called_once()
    params = request_get.call_args.kwargs["params"]
    assert params["dataset"] == "TaiwanInterestRate"
    assert params["data_id"] == rate_type
    assert params["start_date"] == "2026-11-01"
    assert params["end_date"] == "2026-11-30"
    assert request_get.call_args.kwargs["timeout"] == 30
    assert_data(
        data,
        [
            "date",
            "rate_type",
            "institution",
            "tenor",
            "rate_method",
            "annual_rate",
        ],
    )
    assert data.to_dict("records") == rows


def test_taiwan_stock_disposition_securities_period(data_loader):
    df = data_loader.taiwan_stock_disposition_securities_period(
        start_date="2025-01-01",
        end_date="2025-02-01",
        stock_id="6477",
    )
    assert_data(
        df,
        [
            "date",
            "stock_id",
            "stock_name",
            "disposition_cnt",
            "condition",
            "measure",
            "period_start",
            "period_end",
        ],
    )


def test_taiwan_stock_industry_chain(data_loader):
    df = data_loader.taiwan_stock_industry_chain()
    assert_data(
        df,
        [
            "stock_id",
            "industry",
            "sub_industry",
            "date",
        ],
    )


def test_cnn_fear_greed_index(data_loader):
    df = data_loader.cnn_fear_greed_index(
        start_date="2020-04-01",
        end_date="2020-04-10",
    )
    assert_data(
        df,
        [
            "date",
            "fear_greed",
            "fear_greed_emotion",
        ],
    )


def test_taiwan_stock_every5seconds_index(data_loader):
    df = data_loader.taiwan_stock_every5seconds_index(
        data_id="Automobile",
        date="2025-05-09",
    )
    assert_data(
        df,
        [
            "date",
            "time",
            "stock_id",
            "price",
            "kind",
        ],
    )


def test_taiwan_stock_trading_date(data_loader):
    df = data_loader.taiwan_stock_trading_date(
        start_date="2025-01-01",
        end_date="2025-02-01",
    )
    assert_data(
        df,
        [
            "date",
        ],
    )


def test_taiwan_stock_split_price(data_loader):
    df = data_loader.taiwan_stock_split_price(
        start_date="2025-06-01",
        end_date="2025-07-01",
    )
    assert_data(
        df,
        [
            "date",
            "stock_id",
            "type",
            "before_price",
            "after_price",
            "max_price",
            "min_price",
            "open_price",
        ],
    )


def test_taiwan_stock_par_value_change(data_loader):
    df = data_loader.taiwan_stock_par_value_change(
        start_date="2025-06-01",
        end_date="2025-07-01",
    )
    assert_data(
        df,
        [
            "date",
            "stock_id",
            "stock_name",
            "before_close",
            "after_ref_close",
            "after_ref_max",
            "after_ref_min",
            "after_ref_open",
        ],
    )


def test_taiwan_stock_suspended(data_loader):
    df = data_loader.taiwan_stock_suspended(
        start_date="2020-01-01",
        end_date="2026-01-01",
    )
    assert_data(
        df,
        [
            "date",
            "stock_id",
            "suspension_time",
            "resumption_date",
            "resumption_time",
        ],
    )
    assert len(df) >= 1000


def test_taiwan_stock_day_trading_suspension(data_loader):
    df = data_loader.taiwan_stock_day_trading_suspension(
        start_date="2020-01-01",
        end_date="2026-01-01",
    )
    assert_data(
        df,
        [
            "stock_id",
            "date",
            "end_date",
            "reason",
        ],
    )
    assert len(df) >= 1000


def test_taiwan_stock_day_trading_borrowing_fee_rate(data_loader):
    df = data_loader.taiwan_stock_day_trading_borrowing_fee_rate(
        stock_id="2330",
        start_date="2024-01-01",
        end_date="2025-01-01",
    )
    assert_data(
        df,
        [
            "date",
            "stock_id",
            "stock_name",
            "InvestorBorrowedShares",
            "InvestorBorrowingFeeRate",
        ],
    )
    assert len(df) >= 1


def test_taiwan_option_vix(data_loader):
    df = data_loader.taiwan_option_vix(
        start_date="2026-06-01",
        end_date="2026-06-02",
    )
    assert_data(
        df,
        [
            "date",
            "time",
            "vix",
        ],
    )
    assert len(df) >= 1


def test_taiwan_stock_convertible_bond_monthly_analysis(data_loader):
    df = data_loader.taiwan_stock_convertible_bond_monthly_analysis(
        cb_id="11011",
        start_date="2026-05-01",
        end_date="2026-05-02",
    )
    assert_data(
        df,
        [
            "cb_id",
            "cb_name",
            "cb_name_en",
            "custody_balance",
            "last_month_balance",
            "change",
            "change_percent",
            "issued_units",
            "custody_accounts",
            "pledged_units",
            "date",
        ],
    )
    assert len(df) >= 1


def test_taiwan_stock_convertible_bond_put_provision(data_loader):
    df = data_loader.taiwan_stock_convertible_bond_put_provision(
        cb_id="14773",
        start_date="2011-06-01",
        end_date="2011-06-30",
    )
    assert_data(
        df,
        [
            "date",
            "cb_id",
            "cb_name",
            "PutPrice",
            "PutYieldRate",
        ],
    )
    assert len(df) >= 1


def test_get_stock_id_list(data_loader):
    stock_id_list = data_loader._get_stock_id_list(
        date="2025-12-08",
    )
    assert len(stock_id_list) < 3000


def test_taiwan_futures_final_settlement_price(data_loader):
    df = data_loader.taiwan_futures_final_settlement_price(
        futures_id="TX",
        start_date="2024-01-01",
        end_date="2024-12-31",
    )
    assert_data(
        df,
        [
            "date",
            "contract_month",
            "futures_type",
            "futures_id",
            "futures_name",
            "settlement_price",
            "underlying_code",
            "notional_value",
        ],
    )


def test_taiwan_stock_price_limit(data_loader):
    df = data_loader.taiwan_stock_price_limit(
        stock_id="2330",
        start_date="2024-01-01",
        end_date="2024-01-31",
    )
    assert_data(
        df,
        [
            "date",
            "stock_id",
            "reference_price",
            "limit_up",
            "limit_down",
        ],
    )


def test_taiwan_futures_spread_trading(data_loader):
    df = data_loader.taiwan_futures_spread_trading(
        futures_id="TX",
        start_date="2024-01-01",
        end_date="2024-12-31",
    )
    assert_data(
        df,
        [
            "date",
            "futures_id",
            "contract_date",
            "open",
            "max",
            "min",
            "close",
            "best_bid",
            "best_ask",
            "historical_max",
            "historical_min",
            "spread_to_spread_volume",
            "spread_to_single_volume",
            "trading_session",
        ],
    )


FUTURES_BASIS_ROWS = [
    {
        "date": "2026-12-30",
        "futures_id": "TX",
        "contract_date": "202701",
        "underlying_id": "TAIEX",
        "underlying_price": 39075.91,
        "settlement_price": 39190.0,
        "basis": -114.09,
        "basis_per": -0.292,
    },
    {
        "date": "2026-12-30",
        "futures_id": "MTX",
        "contract_date": "202701",
        "underlying_id": "TAIEX",
        "underlying_price": 39075.91,
        "settlement_price": 39190.0,
        "basis": -114.09,
        "basis_per": -0.292,
    },
]


@pytest.mark.parametrize(
    "futures_id, end_date, rows",
    [
        ("TX", "2026-12-30", FUTURES_BASIS_ROWS[:1]),
        # 不帶代號: 只帶 start_date, 回傳單日全部期貨
        ("", "", FUTURES_BASIS_ROWS),
    ],
)
def test_taiwan_futures_basis_mock(futures_id, end_date, rows):
    # mock HTTP 回應, 不打真 FinMind API
    response = mock.Mock()
    response.json.return_value = {"msg": "success", "status": 200, "data": rows}
    loader = DataLoader()
    with mock.patch(
        "FinMind.data.finmind_api.request_get", return_value=response
    ) as request_get:
        data = loader.taiwan_futures_basis(
            futures_id=futures_id,
            start_date="2026-12-30",
            end_date=end_date,
            timeout=30,
        )
    request_get.assert_called_once()
    params = request_get.call_args.kwargs["params"]
    assert params["dataset"] == "TaiwanFuturesBasis"
    assert params["data_id"] == futures_id
    assert params["start_date"] == "2026-12-30"
    assert params["end_date"] == end_date
    assert request_get.call_args.kwargs["timeout"] == 30
    assert_data(
        data,
        [
            "date",
            "futures_id",
            "contract_date",
            "underlying_id",
            "underlying_price",
            "settlement_price",
            "basis",
            "basis_per",
        ],
    )
    assert data.to_dict("records") == rows


def test_taiwan_futures_basis_id_list_mock():
    # 多個期貨代號走非同步批次下載, 參數需原樣傳入 get_data
    loader = DataLoader()
    with mock.patch.object(loader, "get_data") as get_data:
        loader.taiwan_futures_basis(
            start_date="2026-12-30",
            end_date="2026-12-30",
            use_async=True,
            futures_id_list=["TX", "CDF"],
        )
    get_data.assert_called_once_with(
        dataset="TaiwanFuturesBasis",
        data_id="",
        start_date="2026-12-30",
        end_date="2026-12-30",
        timeout=None,
        use_async=True,
        data_id_list=["TX", "CDF"],
    )


def test_taiwan_futures_spread_tick(data_loader):
    df = data_loader.taiwan_futures_spread_tick(
        futures_id="CAF",
        date="2026-06-09",
    )
    assert_data(
        df,
        [
            "contract_date",
            "date",
            "time",
            "far_price",
            "futures_id",
            "near_price",
            "price",
            "spread_to_spread",
            "volume",
        ],
    )


def test_taiwan_option_final_settlement_price(data_loader):
    df = data_loader.taiwan_option_final_settlement_price(
        option_id="TXO",
        start_date="2024-01-01",
        end_date="2024-12-31",
    )
    assert_data(
        df,
        [
            "date",
            "contract_month",
            "option_type",
            "option_id",
            "option_name",
            "settlement_price",
            "underlying_code",
            "notional_value",
        ],
    )


def test_taiwan_stock_block_trade(data_loader):
    df = data_loader.taiwan_stock_block_trade(
        stock_id="2330",
        start_date="2026-04-01",
        end_date="2026-04-30",
    )
    assert_data(
        df,
        [
            "date",
            "stock_id",
            "trade_type",
            "price",
            "volume",
            "trading_money",
        ],
    )


def test_taiwan_stock_after_hours_fixed_price_trading(data_loader):
    try:
        df = data_loader.taiwan_stock_after_hours_fixed_price_trading(
            stock_id="2330",
            start_date="2025-09-22",
            end_date="2025-09-22",
        )
    except Exception as error_msg:
        # 新資料集：正式 API 尚未部署 enum 前會回 dataset 不合法；先跳過
        pytest.skip(
            f"TaiwanStockAfterHoursFixedPriceTrading 尚未部署：{error_msg}"
        )
    if len(df) == 0:
        pytest.skip("TaiwanStockAfterHoursFixedPriceTrading 尚未 backfill")
    assert_data(
        df,
        [
            "date",
            "stock_id",
            "market",
            "price",
            "volume",
            "trading_turnover",
            "trading_money",
            "unfilled_buy_volume",
            "unfilled_sell_volume",
        ],
    )
    assert (df["market"] == "twse").all()


INDUSTRY_CATEGORY_HISTORY_ROWS = [
    {
        "stock_id": "2340",
        "seq": 0,
        "stock_name": "台亞",
        "type": "twse",
        "industry_category": "光電業",
        "start_date": "2016-01-26",
        "end_date": "2022-02-20",
    },
    {
        "stock_id": "2340",
        "seq": 1,
        "stock_name": "台亞",
        "type": "twse",
        "industry_category": "半導體業",
        "start_date": "2023-12-03",
        "end_date": "2026-12-29",
    },
    {
        "stock_id": "9930",
        "seq": 0,
        "stock_name": "中聯資源",
        "type": "twse",
        "industry_category": "其他業",
        "start_date": "2016-01-26",
        "end_date": "2022-02-20",
    },
    {
        "stock_id": "9930",
        "seq": 1,
        "stock_name": "中聯資源",
        "type": "twse",
        "industry_category": "綠能環保",
        "start_date": "2023-12-03",
        "end_date": "2026-12-29",
    },
]


@pytest.mark.parametrize(
    "stock_id, rows",
    [
        ("2340", INDUSTRY_CATEGORY_HISTORY_ROWS[:2]),
        ("", INDUSTRY_CATEGORY_HISTORY_ROWS),
    ],
)
def test_taiwan_stock_industry_category_history_mock(stock_id, rows):
    # mock HTTP 回應, 不打真 FinMind API
    response = mock.Mock()
    response.json.return_value = {"msg": "success", "status": 200, "data": rows}
    loader = DataLoader()
    with mock.patch(
        "FinMind.data.finmind_api.request_get", return_value=response
    ) as request_get:
        data = loader.taiwan_stock_industry_category_history(
            stock_id=stock_id,
            timeout=30,
        )
    request_get.assert_called_once()
    params = request_get.call_args.kwargs["params"]
    assert params["dataset"] == "TaiwanStockIndustryCategoryHistory"
    assert params["data_id"] == stock_id
    # 本表沒有日期篩選, 不帶 start_date / end_date
    assert not params.get("start_date")
    assert not params.get("end_date")
    assert request_get.call_args.kwargs["timeout"] == 30
    assert_data(
        data,
        [
            "stock_id",
            "seq",
            "stock_name",
            "type",
            "industry_category",
            "start_date",
            "end_date",
        ],
    )
    assert data.to_dict("records") == rows


GOLD_SPOT_PRICE_ROWS = [
    {
        "date": "2026-12-15",
        "stock_id": "AU9901",
        "max": 14840.0,
        "min": 14619.0,
        "average_price": 14712.8,
        "Trading_Volume": 595,
        "Trading_turnover": 146,
    },
    {
        "date": "2026-12-15",
        "stock_id": "AU9902",
        "max": 14818.0,
        "min": 14635.0,
        "average_price": 14745.9,
        "Trading_Volume": 228,
        "Trading_turnover": 24,
    },
]


@pytest.mark.parametrize(
    "stock_id, rows",
    [
        ("AU9901", GOLD_SPOT_PRICE_ROWS[:1]),
        ("", GOLD_SPOT_PRICE_ROWS),
    ],
)
def test_taiwan_gold_spot_price_mock(stock_id, rows):
    # mock HTTP 回應, 不打真 FinMind API
    response = mock.Mock()
    response.json.return_value = {"msg": "success", "status": 200, "data": rows}
    loader = DataLoader()
    with mock.patch(
        "FinMind.data.finmind_api.request_get", return_value=response
    ) as request_get:
        data = loader.taiwan_gold_spot_price(
            stock_id=stock_id,
            start_date="2026-12-15",
            end_date="2026-12-15",
            timeout=30,
        )
    request_get.assert_called_once()
    params = request_get.call_args.kwargs["params"]
    assert params["dataset"] == "TaiwanGoldSpotPrice"
    assert params["data_id"] == stock_id
    assert params["start_date"] == "2026-12-15"
    assert params["end_date"] == "2026-12-15"
    assert request_get.call_args.kwargs["timeout"] == 30
    assert_data(
        data,
        [
            "date",
            "stock_id",
            "max",
            "min",
            "average_price",
            "Trading_Volume",
            "Trading_turnover",
        ],
    )
    assert data.to_dict("records") == rows


OPTION_BLOCK_TRADING_DAILY_REPORT_ROWS = [
    {
        "date": "2026-12-24",
        "option_id": "TXO",
        "contract_date": "202701",
        "strike_price": 39300.0,
        "call_put": "call",
        "price": 965.0,
        "dealer_code": "F002000",
        "dealer_name": "永豐期貨",
        "buy": 433,
        "sell": 0,
        "trading_session": "position",
    },
    {
        "date": "2026-12-24",
        "option_id": "TXO",
        "contract_date": "202701",
        "strike_price": 39500.0,
        "call_put": "call",
        "price": 885.0,
        "dealer_code": "F002000",
        "dealer_name": "永豐期貨",
        "buy": 0,
        "sell": 436,
        "trading_session": "position",
    },
    {
        "date": "2026-12-24",
        "option_id": "TXO",
        "contract_date": "202701",
        "strike_price": 39300.0,
        "call_put": "call",
        "price": 965.0,
        "dealer_code": "F034999",
        "dealer_name": "澳帝華期貨自營",
        "buy": 0,
        "sell": 433,
        "trading_session": "position",
    },
    {
        "date": "2026-12-24",
        "option_id": "TXO",
        "contract_date": "202701",
        "strike_price": 39500.0,
        "call_put": "call",
        "price": 885.0,
        "dealer_code": "F034999",
        "dealer_name": "澳帝華期貨自營",
        "buy": 436,
        "sell": 0,
        "trading_session": "position",
    },
]


def _call_with_mock_response(method_name, rows, **kwargs):
    # mock HTTP 回應, 不打真 FinMind API
    response = mock.Mock()
    response.json.return_value = {"msg": "success", "status": 200, "data": rows}
    loader = DataLoader()
    with mock.patch(
        "FinMind.data.finmind_api.request_get", return_value=response
    ) as request_get:
        data = getattr(loader, method_name)(**kwargs)
    request_get.assert_called_once()
    return data, request_get.call_args


@pytest.mark.parametrize("option_id", ["TXO", ""])
def test_taiwan_option_block_trading_daily_report_mock(option_id):
    data, call_args = _call_with_mock_response(
        "taiwan_option_block_trading_daily_report",
        OPTION_BLOCK_TRADING_DAILY_REPORT_ROWS,
        option_id=option_id,
        date="2026-12-24",
        timeout=30,
    )
    params = call_args.kwargs["params"]
    assert params["dataset"] == "TaiwanOptionBlockTradingDailyReport"
    assert params["data_id"] == option_id
    assert params["start_date"] == "2026-12-24"
    # 單次只回一天, 不送結束日期
    assert params["end_date"] == ""
    assert call_args.kwargs["timeout"] == 30
    assert_data(
        data,
        [
            "date",
            "option_id",
            "contract_date",
            "strike_price",
            "call_put",
            "price",
            "dealer_code",
            "dealer_name",
            "buy",
            "sell",
            "trading_session",
        ],
    )
    assert data.to_dict("records") == OPTION_BLOCK_TRADING_DAILY_REPORT_ROWS


@pytest.mark.parametrize("futures_id", ["TX", ""])
def test_taiwan_futures_block_trading_daily_report_mock(futures_id):
    # 只驗證送出的參數; 沒有資料的日子回傳空 DataFrame
    data, call_args = _call_with_mock_response(
        "taiwan_futures_block_trading_daily_report",
        [],
        futures_id=futures_id,
        date="2026-12-24",
        timeout=30,
    )
    params = call_args.kwargs["params"]
    assert params["dataset"] == "TaiwanFuturesBlockTradingDailyReport"
    assert params["data_id"] == futures_id
    assert params["start_date"] == "2026-12-24"
    assert params["end_date"] == ""
    assert call_args.kwargs["timeout"] == 30
    assert data.empty


def test_taiwan_stock_loan_collateral_balance(data_loader):
    df = data_loader.taiwan_stock_loan_collateral_balance(
        stock_id="2330",
        start_date="2025-01-02",
        end_date="2025-01-31",
    )
    assert_data(
        df,
        [
            "date",
            "stock_id",
            "market",
            "MarginPreviousDayBalance",
            "MarginBuy",
            "MarginSell",
            "MarginCashRedemption",
            "MarginCurrentDayBalance",
            "MarginNextDayQuota",
            "SecuritiesFirmLoanPreviousDayBalance",
            "SecuritiesFirmLoanBuy",
            "SecuritiesFirmLoanSell",
            "SecuritiesFirmLoanCashRedemption",
            "SecuritiesFirmLoanReplacement",
            "SecuritiesFirmLoanCurrentDayBalance",
            "SecuritiesFirmLoanNextDayQuota",
            "UnrestrictedLoanPreviousDayBalance",
            "UnrestrictedLoanBuy",
            "UnrestrictedLoanSell",
            "UnrestrictedLoanCashRedemption",
            "UnrestrictedLoanReplacement",
            "UnrestrictedLoanCurrentDayBalance",
            "UnrestrictedLoanNextDayQuota",
            "SecuritiesFinanceSecuredLoanPreviousDayBalance",
            "SecuritiesFinanceSecuredLoanBuy",
            "SecuritiesFinanceSecuredLoanSell",
            "SecuritiesFinanceSecuredLoanCashRedemption",
            "SecuritiesFinanceSecuredLoanReplacement",
            "SecuritiesFinanceSecuredLoanCurrentDayBalance",
            "SecuritiesFinanceSecuredLoanNextDayQuota",
            "SettlementMarginPreviousDayBalance",
            "SettlementMarginBuy",
            "SettlementMarginSell",
            "SettlementMarginCashRedemption",
            "SettlementMarginReplacement",
            "SettlementMarginCurrentDayBalance",
            "SettlementMarginNextDayQuota",
        ],
    )


def test_taiwan_stock_active_etf_holding(data_loader):
    try:
        df = data_loader.taiwan_stock_active_etf_holding(
            stock_id="00980A",
            start_date="2025-05-05",
            end_date="2025-05-31",
        )
    except Exception as error_msg:
        # 新資料集：正式 API 尚未部署 enum 前會回 dataset 不合法；先跳過
        pytest.skip(f"TaiwanStockActiveETFHolding 尚未部署：{error_msg}")
    if len(df) == 0:
        pytest.skip("TaiwanStockActiveETFHolding 尚未 backfill")
    assert_data(
        df,
        [
            "date",
            "stock_id",
            "component_stock_id",
            "component_stock_name",
            "asset_type",
            "shares",
            "weight",
            "market_value",
            "currency",
        ],
    )


def test_taiwan_stock_active_etf_holding_change(data_loader):
    try:
        df = data_loader.taiwan_stock_active_etf_holding_change(
            stock_id="00980A",
            start_date="2025-05-05",
            end_date="2025-05-31",
        )
    except Exception as error_msg:
        # 新資料集：正式 API 尚未部署 enum 前會回 dataset 不合法；先跳過
        pytest.skip(f"TaiwanStockActiveETFHoldingChange 尚未部署：{error_msg}")
    if len(df) == 0:
        pytest.skip("TaiwanStockActiveETFHoldingChange 尚未 backfill")
    assert_data(
        df,
        [
            "date",
            "stock_id",
            "component_stock_id",
            "component_stock_name",
            "buy",
            "sell",
        ],
    )


def test_taiwan_asset_swap_fixed_income_daily(data_loader):
    df = data_loader.taiwan_asset_swap_fixed_income_daily(
        stock_id="17172",
        start_date="2026-06-01",
        end_date="2026-06-30",
    )
    assert_data(
        df,
        [
            "date",
            "stock_id",
            "stock_name",
            "notional_amount",
            "number_of_transactions",
            "rate_lowest",
            "rate_highest",
            "rate_average",
            "contract_term_years",
        ],
    )


def test_taiwan_asset_swap_option_daily(data_loader):
    df = data_loader.taiwan_asset_swap_option_daily(
        stock_id="17172",
        start_date="2026-06-01",
        end_date="2026-06-30",
    )
    assert_data(
        df,
        [
            "date",
            "stock_id",
            "stock_name",
            "notional_amount",
            "number_of_transactions",
            "premium_lowest",
            "premium_highest",
            "premium_average",
            "contract_term_years",
        ],
    )


def test_taiwan_stock_industry_chain_money_flow(data_loader):
    try:
        df = data_loader.taiwan_stock_industry_chain_money_flow(
            date="2026-07-17",
        )
    except Exception as error_msg:
        # 新資料集：正式 API 尚未部署 enum 前會回 dataset 不合法；先跳過
        pytest.skip(f"TaiwanStockIndustryChainMoneyFlow 尚未部署：{error_msg}")
    if len(df) == 0:
        pytest.skip("TaiwanStockIndustryChainMoneyFlow 尚未 backfill")
    assert_data(
        df,
        [
            "date",
            "industry",
            "sub_industry",
            "stock_count",
            "trading_volume",
            "trading_money",
            "trading_money_pct",
        ],
    )
    # 產業鏈總計列（sub_industry=""）與子產業明細列皆存在
    assert (df["sub_industry"] == "").any()
    assert (df["sub_industry"] != "").any()
