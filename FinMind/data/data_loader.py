import typing

import pandas as pd

from FinMind.data.finmind_api import FinMindApi
from FinMind.schema.data import Dataset
from FinMind.utility.kbar import (
    kbar_api_period,
    parse_kbar_period,
    resample_kbar,
)


def _kbar_extra_params(
    api_period: typing.Optional[str],
) -> typing.Optional[typing.Dict[str, str]]:
    # 1 分 K 不帶 period, 與舊版送出的 request 完全相同
    if api_period is None or api_period == "1min":
        return None
    return {"period": api_period}


class DataLoader(FinMindApi):
    def __init__(self, token: str = ""):
        super(DataLoader, self).__init__(token=token)
        self.login_by_token(api_token=token)
        self.feature = Feature(self)

    def taiwan_stock_info(self, timeout: int = None) -> pd.DataFrame:
        """get 台股總覽
        :param timeout (int): timeout seconds, default None

        :return: 台股總覽 TaiwanStockInfo
        :rtype pd.DataFrame
        :rtype column industry_category (str): 產業別
        :rtype column stock_id (str): 股票代碼
        :rtype column stock_name (str): 股票名稱
        :rtype column type (str): 市場別
        """
        stock_info = self.get_data(
            dataset=Dataset.TaiwanStockInfo, timeout=timeout
        )
        return stock_info

    def taiwan_stock_industry_category_history(
        self,
        stock_id: str = "",
        timeout: int = None,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 產業類別歷程（每檔股票在哪段期間屬於哪個產業別）
        :param stock_id (str): 股票代號("2340")，不帶時回傳全部股票
        :param timeout (int): timeout seconds, default None
        :param stock_id_list (List[str]): 多檔股票代號，非同步批次下載

        資料區間：上市、上櫃 2016-01-26 起，興櫃 2018-07-19 起；
        本表沒有日期篩選，不需要 start_date。
        start_date、end_date 是該段第一次、最後一次觀察到的日期，
        實際變更日落在「上一段 end_date 之後、這一段 start_date
        之前（含）」；每檔最後一段的 end_date 為最新觀察日，即現行分類。
        資料來源：證交所 ISIN 一覽表（歷史時點取自網頁封存）。

        :return: 產業類別歷程 TaiwanStockIndustryCategoryHistory
        :rtype pd.DataFrame
        :rtype column stock_id (str): 股票代碼
        :rtype column seq (int): 期間序號（0 起，依時間排序）
        :rtype column stock_name (str): 股票名稱（該段最後一次觀察到的名稱）
        :rtype column type (str): 市場別("twse", "tpex", "emerging")
        :rtype column industry_category (str): 產業別（官方原文）
        :rtype column start_date (str): 該段第一次觀察到的日期
        :rtype column end_date (str): 該段最後一次觀察到的日期
        """
        industry_category_history = self.get_data(
            dataset=Dataset.TaiwanStockIndustryCategoryHistory,
            data_id=stock_id,
            timeout=timeout,
            data_id_list=stock_id_list,
        )
        return industry_category_history

    def taiwan_stock_info_with_warrant(
        self, timeout: int = None
    ) -> pd.DataFrame:
        """get 台股總覽(包含權證)
        :param timeout (int): timeout seconds, default None

        :return: 台股總覽 TaiwanStockInfoWithWarrant
        :rtype pd.DataFrame
        :rtype column industry_category (str): 產業別
        :rtype column stock_id (str): 股票代碼
        :rtype column stock_name (str): 股票名稱
        :rtype column type (str): 市場別
        """
        stock_info = self.get_data(
            dataset=Dataset.TaiwanStockInfoWithWarrant, timeout=timeout
        )
        return stock_info

    def taiwan_stock_active_etf_info(self, timeout: int = None) -> pd.DataFrame:
        """get 主動式ETF清單（台灣掛牌主動式ETF 代號/名稱/分類/市場別）
        :param timeout (int): timeout seconds, default None

        :return: 主動式ETF清單 TaiwanStockActiveETFInfo
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column stock_id (str): ETF 代碼
        :rtype column stock_name (str): ETF 名稱
        :rtype column category (str): 分類
        :rtype column type (str): 市場別
        """
        stock_info = self.get_data(
            dataset=Dataset.TaiwanStockActiveETFInfo, timeout=timeout
        )
        return stock_info

    def taiwan_securities_trader_info(
        self, timeout: int = None
    ) -> pd.DataFrame:
        """get 證券商資訊表
        :param timeout (int): timeout seconds, default None

        :return: 證券商資訊表 TaiwanSecuritiesTraderInfo
        :rtype pd.DataFrame
        :rtype column securities_trader_id (str): 券商代碼
        :rtype column securities_trader (str): 券商名稱
        :rtype column date (str): 開業日
        :rtype column address (str): 地址
        :rtype column phone (str): 電話
        """
        securities_trader_info = self.get_data(
            dataset=Dataset.TaiwanSecuritiesTraderInfo, timeout=timeout
        )
        return securities_trader_info

    def taiwan_stock_daily(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 台灣股價資料表
        :param stock_id (str): 股票代號("2330")
        :param start_date (str): 開始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 台灣股價資料表 TaiwanStockPrice
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column stock_id (str): 股票代碼
        :rtype column Trading_Volume (int): 成交量
        :rtype column Trading_money (int): 成交金額
        :rtype column open (float): 開盤價
        :rtype column max (float): 最高價
        :rtype column min (float): 最低價
        :rtype column close (float): 收盤價
        :rtype column spread (float): 漲跌幅
        :rtype column Trading_turnover (float): 交易筆數
        """
        stock_price = self.get_data(
            dataset=Dataset.TaiwanStockPrice,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return stock_price

    def taiwan_stock_daily_adj(
        self,
        stock_id: str,
        start_date: str,
        end_date: str,
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 還原股價, 主要採用向前還原
        :param stock_id (str):stock_id: 股票代號("2330")
        :param start_date (str): 開始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 還原股價
        :rtype pd.DataFrame
        :rtype date datetime64[ns])
        :rtype stock_id (str)
        :rtype Trading_Volume (float)
        :rtype Trading_money (float)
        :rtype open (float)
        :rtype max (float)
        :rtype min (float)
        :rtype close (float)
        :rtype spread (float)
        :rtype Trading_turnover (float)
        """
        stock_price = self.get_data(
            dataset=Dataset.TaiwanStockPriceAdj,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return stock_price

    def taiwan_stock_tick(
        self,
        stock_id: str = None,
        date: str = "",
        stock_id_list: typing.List[str] = None,
        timeout: int = None,
        use_async: bool = False,
        use_object: bool = False,
    ) -> pd.DataFrame:
        """get 台灣股價歷史逐筆資料表 TaiwanStockPriceTick
        :param stock_id (str): 股票代號("2330")
        :param date (str): 資料日期 ("2021-03-06")
        :param stock_id_list (typing.List[str]): 股票代號列表 (["2330", "2317"])
        :param timeout (int): timeout seconds, default None
        :param use_async (bool): 是否使用非同步下載, default False
        :param use_object (bool): 是否透過 signed URL 下載整日 parquet 資料物件,
            設為 True 時忽略 stock_id, stock_id_list, use_async 參數, default False

        :return: 台灣股價歷史逐筆資料表 TaiwanStockPriceTick
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column stock_id (str): 股票代碼
        :rtype column deal_price (float): 成交價
        :rtype column volume (int): 成交量
        """
        if use_object:
            return self.get_object(
                dataset=Dataset.TaiwanStockPriceTick,
                date=date,
                timeout=timeout,
            )
        self._require_data_id(
            Dataset.TaiwanStockPriceTick, "stock_id", stock_id, stock_id_list
        )
        stock_tick = self.get_data(
            dataset=Dataset.TaiwanStockPriceTick,
            data_id=stock_id,
            data_id_list=stock_id_list,
            start_date=date,
            timeout=timeout,
            use_async=use_async,
        )
        return stock_tick

    def taiwan_stock_per_pbr(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 個股 PER、PBR 資料
        :param stock_id (str): 股票代號("2330")
        :param start_date (str): 起始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 個股 PER、PBR 資料表 TaiwanStockPER
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column stock_id (str): 股票代碼
        :rtype column dividend_yield (float): 殖利率
        :rtype column PER (float): 本益比
        :rtype column PBR (float): 股價淨值比
        """
        stock_per_pbr = self.get_data(
            dataset=Dataset.TaiwanStockPER,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return stock_per_pbr

    def taiwan_stock_book_and_trade(
        self, date: str, timeout: int = None
    ) -> pd.DataFrame:
        """get 每 5 秒委託成交統計
        :param date (str): 資料日期 ("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 每 5 秒委託成交統計 TaiwanStockStatisticsOfOrderBookAndTrade
        :rtype pd.DataFrame
        :rtype column Time (str): 時間
        :rtype column TotalBuyOrder (int): 累積委託買進筆數
        :rtype column TotalBuyVolume (int): 累積委託買進數量
        :rtype column TotalSellOrder (int): 累積委託賣出筆數
        :rtype column TotalSellVolume (int): 累積委託賣出數量
        :rtype column TotalDealOrder (int): 累積成交筆數
        :rtype column TotalDealVolume (int): 累積成交數量
        :rtype column TotalDealMoney (int): 累積成交金額
        :rtype column date (str): 日期
        """
        stock_book_and_trade = self.get_data(
            dataset=Dataset.TaiwanStockStatisticsOfOrderBookAndTrade,
            start_date=date,
            timeout=timeout,
        )
        return stock_book_and_trade

    def tse(self, date: str, timeout: int = None) -> pd.DataFrame:
        """get 加權指數
        :param start_date (str): 日期("2018-01-01")
        :param timeout (int): timeout seconds, default None

        :return: 加權指數 TaiwanVariousIndicators5Seconds
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column TAIEX (float): 加權指數
        """
        tse = self.get_data(
            dataset=Dataset.TaiwanVariousIndicators5Seconds,
            start_date=date,
            timeout=timeout,
        )
        return tse

    def taiwan_stock_day_trading(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 當日沖銷交易標的及成交量值
        :param stock_id (str): 股票代號("2330")
        :param start_date (str): 開始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 當日沖銷交易標的及成交量值 TaiwanStockDayTrading
        :rtype pd.DataFrame
        :rtype column stock_id (str): 股票代碼
        :rtype column date (str): 日期
        :rtype column BuyAfterSale (str): 可否當沖
        :rtype column Volume (int): 成交量
        :rtype column BuyAmount (int): 買進金額
        :rtype column SellAmount (int): 賣出金額
        """
        stock_day_trading = self.get_data(
            dataset=Dataset.TaiwanStockDayTrading,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return stock_day_trading

    def taiwan_stock_government_bank_buy_sell(
        self,
        start_date: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 當日八大行庫對各股買賣股數和金額
        :param start_date (str): 開始日期("2023-01-10")
        :param end_date (str): 結束日期("2023-01-10")
        :param timeout (int): timeout seconds, default None

        :return: 當日八大行庫對各股買賣股數和金 TaiwanStockGovernmentBankBuySell
        :rtype pd.DataFrame
        :rtype column stock_id (str): 股票代碼
        :rtype column date (str): 日期
        :rtype column buy_amount (int): 買進金額
        :rtype column sell_amount (int): 買出金額
        :rtype column buy (int): 買進股數
        :rtype column sell (int): 賣出股數
        :rtype column bank_name (str): 銀行名稱
        """
        stock_government_bank_buy_sell = self.get_data(
            dataset=Dataset.TaiwanStockGovernmentBankBuySell,
            start_date=start_date,
            end_date="",
            timeout=timeout,
        )
        return stock_government_bank_buy_sell

    def taiwan_stock_block_trade(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 鉅額交易日成交資訊（逐筆，Sponsor）
        :param stock_id (str): 股票代號("2330")
        :param start_date (str): 起始日期("2026-04-01")
        :param end_date (str): 結束日期("2026-04-30")
        :param timeout (int): timeout seconds, default None

        :return: 鉅額交易日成交資訊 TaiwanStockBlockTrade
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column stock_id (str): 股票代碼
        :rtype column trade_type (str): 交易別
        :rtype column price (float): 成交價
        :rtype column volume (int): 成交股數
        :rtype column trading_money (int): 成交金額
        """
        stock_block_trade = self.get_data(
            dataset=Dataset.TaiwanStockBlockTrade,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return stock_block_trade

    def taiwan_stock_after_hours_fixed_price_trading(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 盤後定價交易（Backer）
        Taiwan Stock After-Hours Fixed-Price Trading

        上市 2004-12-24 ~ now；上櫃自 2011-01-03 起。
        收錄官方表全部證券，含當天無盤後成交（volume=0）的列；
        上市無成交列的 price 為當日定價（收盤價），上櫃無成交列 price 為 0。

        :param stock_id (str): 股票代號("2330")
        :param start_date (str): 起始日期("2025-09-01")
        :param end_date (str): 結束日期("2025-09-30")
        :param timeout (int): timeout seconds, default None

        :return: 盤後定價交易 TaiwanStockAfterHoursFixedPriceTrading
        :rtype pd.DataFrame
        :rtype column date (str): 日期 Date
        :rtype column stock_id (str): 股票代號 Stock ID
        :rtype column market (str): 市場別，twse 上市、tpex 上櫃
            Market (twse: listed, tpex: OTC)
        :rtype column price (float): 成交價，盤後定價成交價（元）
            Fixed trading price (TWD)
        :rtype column volume (int): 成交量，單位：張（交易單位），非股
            Trading volume (lots)
        :rtype column trading_turnover (int): 成交筆數 Number of transactions
        :rtype column trading_money (int): 成交金額（元） Trading value (TWD)
        :rtype column unfilled_buy_volume (int): 未成交買量，
            撮合後剩餘委買量（張） Unfilled buy volume (lots)
        :rtype column unfilled_sell_volume (int): 未成交賣量，
            撮合後剩餘委賣量（張） Unfilled sell volume (lots)
        """
        stock_after_hours_fixed_price_trading = self.get_data(
            dataset=Dataset.TaiwanStockAfterHoursFixedPriceTrading,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return stock_after_hours_fixed_price_trading

    def taiwan_gold_spot_price(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 台灣黃金現貨日成交資訊
        Taiwan Gold Spot Daily Price (TPEx)

        資料區間 2015-01-05 ~ now。
        黃金現貨代號：AU9901 臺銀金、AU9902 一銀金。
        價格單位：新臺幣元／台錢（1 台錢 = 3.75 公克）；成交量單位：台錢。
        2025-10-01 前的成交量已換算成台錢（交易單位當天由台兩改為台錢）。
        當日無成交時，max、min、average_price、Trading_Volume 為 0。
        來源未提供開盤價與收盤價，以最高價、最低價、成交均價呈現。
        資料來源：金融監督管理委員會證券期貨局（櫃買中心），
        依政府資料開放授權條款第 1 版。

        :param stock_id (str): 黃金現貨代號("AU9901")
            不帶時回傳 start_date 當天全部代號（Backer 以上，end_date 不適用）
        :param start_date (str): 起始日期("2026-12-15")
        :param end_date (str): 結束日期("2026-12-15")
        :param timeout (int): timeout seconds, default None

        :return: 台灣黃金現貨日成交資訊 TaiwanGoldSpotPrice
        :rtype pd.DataFrame
        :rtype column date (str): 日期 Date
        :rtype column stock_id (str): 黃金現貨代號 Gold spot ID
        :rtype column max (float): 最高價，當日成交最高價（元／台錢）
            Highest trade price of the day (TWD per mace)
        :rtype column min (float): 最低價，當日成交最低價（元／台錢）
            Lowest trade price of the day (TWD per mace)
        :rtype column average_price (float): 成交均價，當日成交均價（元／台錢）
            Average trade price of the day (TWD per mace)
        :rtype column Trading_Volume (int): 成交量（台錢，1 台錢 = 3.75 公克）
            Trading volume in mace (1 mace = 3.75 g)
        :rtype column Trading_turnover (int): 成交筆數
            Number of trades
        """
        gold_spot_price = self.get_data(
            dataset=Dataset.TaiwanGoldSpotPrice,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
        )
        return gold_spot_price

    def taiwan_stock_loan_collateral_balance(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 借貸款項擔保品餘額表（Sponsor）

        包含融資、證券商證券業務借貸款項、證券商不限用途款項借貸、證金擔保放款、
        證金交割融資的前日餘額、買進、賣出、現償、更換、今日餘額、次一營業日限額。

        :param stock_id (str): 股票代號("2330")
        :param start_date (str): 起始日期("2025-01-02")
        :param end_date (str): 結束日期("2025-01-31")
        :param timeout (int): timeout seconds, default None

        :return: 借貸款項擔保品餘額表 TaiwanStockLoanCollateralBalance
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column stock_id (str): 股票代碼
        :rtype column market (str): 市場別
        :rtype column Margin* (int): 融資相關欄位
            (PreviousDayBalance/Buy/Sell/CashRedemption/CurrentDayBalance/NextDayQuota)
        :rtype column SecuritiesFirmLoan* (int): 證券商證券業務借貸款項相關欄位
        :rtype column UnrestrictedLoan* (int): 證券商不限用途款項借貸相關欄位
        :rtype column SecuritiesFinanceSecuredLoan* (int): 證金擔保放款相關欄位
        :rtype column SettlementMargin* (int): 證金交割融資相關欄位
        """
        stock_loan_collateral_balance = self.get_data(
            dataset=Dataset.TaiwanStockLoanCollateralBalance,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return stock_loan_collateral_balance

    def taiwan_stock_active_etf_holding(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 主動式ETF每日持股明細（Sponsor）

        台灣掛牌主動式ETF（上市 + 上櫃）每日完整投資組合，包含成份標的、
        股數、權重、市值、幣別；買賣標的可由相鄰交易日持股差分取得。

        :param stock_id (str): ETF 代號("00980A")；空字串則取當日全部主動式ETF
        :param start_date (str): 起始日期("2025-05-05")
        :param end_date (str): 結束日期("2025-05-31")
        :param timeout (int): timeout seconds, default None

        :return: 主動式ETF每日持股明細 TaiwanStockActiveETFHolding
        :rtype pd.DataFrame
        :rtype column date (str): 日期（持股基準日）
        :rtype column stock_id (str): ETF 代號
        :rtype column component_stock_id (str): 成份標的代號
        :rtype column component_stock_name (str): 成份標的名稱
        :rtype column asset_type (str): 資產類別
        :rtype column shares (float): 股數
        :rtype column weight (float): 權重(%)
        :rtype column market_value (float): 市值
        :rtype column currency (str): 幣別
        """
        stock_active_etf_holding = self.get_data(
            dataset=Dataset.TaiwanStockActiveETFHolding,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return stock_active_etf_holding

    def taiwan_stock_active_etf_holding_change(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 主動式ETF每日持股異動／買賣（Sponsor）

        台灣掛牌主動式ETF（上市 + 上櫃）每日持股異動，由相鄰交易日持股
        差分推導出的買賣標的，包含成份標的、當日買進股數 buy、當日賣出股數
        sell（皆為整數），每一列僅有 buy／sell 其一為非零值。

        :param stock_id (str): ETF 代號("00980A")；空字串則取當日全部主動式ETF
        :param start_date (str): 起始日期("2025-05-05")
        :param end_date (str): 結束日期("2025-05-31")
        :param timeout (int): timeout seconds, default None

        :return: 主動式ETF每日持股異動 TaiwanStockActiveETFHoldingChange
        :rtype pd.DataFrame
        :rtype column date (str): 日期（異動基準日）
        :rtype column stock_id (str): ETF 代號
        :rtype column component_stock_id (str): 成份標的代號
        :rtype column component_stock_name (str): 成份標的名稱
        :rtype column buy (int): 當日買進股數
        :rtype column sell (int): 當日賣出股數（正值）
        """
        stock_active_etf_holding_change = self.get_data(
            dataset=Dataset.TaiwanStockActiveETFHoldingChange,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return stock_active_etf_holding_change

    def taiwan_stock_margin_purchase_short_sale(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 個股融資融券表
        :param stock_id (str): 股票代號("2330")
        :param start_date (str): 起始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 個股融資融券表 TaiwanStockMarginPurchaseShortSale
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column stock_id (str): 股票代碼
        :rtype column MarginPurchaseBuy (int): 融資買進
        :rtype column MarginPurchaseCashRepayment (int): 融資現金償還
        :rtype column MarginPurchaseLimit (int): 融資限額
        :rtype column MarginPurchaseSell (int): 融資賣出
        :rtype column MarginPurchaseTodayBalance (int): 融資今日餘額
        :rtype column MarginPurchaseYesterdayBalance (int): 融資昨日餘額
        :rtype column Note (str): 註記
        :rtype column OffsetLoanAndShort (int): 資券互抵
        :rtype column ShortSaleBuy (int): 融券買進
        :rtype column ShortSaleCashRepayment (int): 融券償還
        :rtype column ShortSaleLimit (int): 融券限額
        :rtype column ShortSaleSell (int): 融券賣出
        :rtype column ShortSaleTodayBalance (int): 融券今日餘額
        :rtype column ShortSaleYesterdayBalance (int): 融券昨日餘額
        """
        stock_margin = self.get_data(
            dataset=Dataset.TaiwanStockMarginPurchaseShortSale,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return stock_margin

    def taiwan_stock_margin_purchase_short_sale_total(
        self, start_date: str, end_date: str = "", timeout: int = None
    ) -> pd.DataFrame:
        """get 整體市場融資融券表
        :param start_date (str): 起始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 整體市場融資融券表 TaiwanStockTotalMarginPurchaseShortSale
        :rtype pd.DataFrame
        :rtype column TodayBalance (int): 今日餘額
        :rtype column YesBalance (int): 昨日餘額
        :rtype column buy (int): 買進
        :rtype column date (str): 日期
        :rtype column name (str): 種類
        :rtype column Return (int): 現金/券償還
        :rtype column sell (int): 賣出
        """
        stock_margin_total = self.get_data(
            dataset=Dataset.TaiwanStockTotalMarginPurchaseShortSale,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
        )
        return stock_margin_total

    def taiwan_stock_margin_purchase_short_sale_total_tpex(
        self, start_date: str, end_date: str = "", timeout: int = None
    ) -> pd.DataFrame:
        """get 上櫃整體市場融資融券表
        資料區間: 2003-08-01 ~ now
        範圍: 所有上櫃有價證券(含 ETF、ETN 等可信用交易標的)的融資融券合計;
        上市市場請用 taiwan_stock_margin_purchase_short_sale_total, 兩表欄位相同可直接合併
        單位: name 為 MarginPurchase(融資)、ShortSale(融券) 時為張;
        name 為 MarginPurchaseMoney(融資金額) 時為元

        :param start_date (str): 起始日期("2026-12-01")
        :param end_date (str): 結束日期("2026-12-10")
        :param timeout (int): timeout seconds, default None

        :return: 上櫃整體市場融資融券表 TaiwanStockTotalMarginPurchaseShortSaleTPEx
        :rtype pd.DataFrame
        :rtype column TodayBalance (int): 今日餘額
        :rtype column YesBalance (int): 昨日餘額
        :rtype column buy (int): 買進
        :rtype column date (str): 日期
        :rtype column name (str): 種類(MarginPurchase/ShortSale/MarginPurchaseMoney)
        :rtype column Return (int): 現金/券償還
        :rtype column sell (int): 賣出
        """
        stock_margin_total_tpex = self.get_data(
            dataset=Dataset.TaiwanStockTotalMarginPurchaseShortSaleTPEx,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
        )
        return stock_margin_total_tpex

    def taiwan_stock_institutional_investors(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 個股三大法人買賣表
        :param stock_id (str): 股票代號("2330")
        :param start_date (str): 起始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 個股三大法人買賣表 TaiwanStockInstitutionalInvestorsBuySell
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column stock_id (str): 股票代碼
        :rtype column buy (int): 買進
        :rtype column name (str): 類別
        :rtype column sell (int): 賣出
        """
        stock_institutional_investors = self.get_data(
            dataset=Dataset.TaiwanStockInstitutionalInvestorsBuySell,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return stock_institutional_investors

    def taiwan_stock_institutional_investors_wide(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 個股三大法人買賣表（寬表）

        與 taiwan_stock_institutional_investors 相同資料，改為寬表（橫式）：
        每個交易日一列，各法人別買進、賣出攤平成獨立欄位。欄位涵蓋所有歷史
        法人別分類，尚未存在的年代該欄為 0（自營商於 2014-12-01 由合併拆為
        自行買賣／避險、外資自營商於 2018-01-15 起提供）。

        :param stock_id (str): 股票代號("2330")
        :param start_date (str): 起始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 個股三大法人買賣表（寬表）TaiwanStockInstitutionalInvestorsBuySellWide
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column stock_id (str): 股票代碼
        :rtype column Foreign_Investor_buy (int): 外資買進
        :rtype column Foreign_Investor_sell (int): 外資賣出
        :rtype column Foreign_Dealer_Self_buy (int): 外資自營商買進
        :rtype column Foreign_Dealer_Self_sell (int): 外資自營商賣出
        :rtype column Investment_Trust_buy (int): 投信買進
        :rtype column Investment_Trust_sell (int): 投信賣出
        :rtype column Dealer_buy (int): 自營商買進（合併，舊制）
        :rtype column Dealer_sell (int): 自營商賣出（合併，舊制）
        :rtype column Dealer_self_buy (int): 自營商買進（自行買賣）
        :rtype column Dealer_self_sell (int): 自營商賣出（自行買賣）
        :rtype column Dealer_Hedging_buy (int): 自營商買進（避險）
        :rtype column Dealer_Hedging_sell (int): 自營商賣出（避險）
        """
        stock_institutional_investors_wide = self.get_data(
            dataset=Dataset.TaiwanStockInstitutionalInvestorsBuySellWide,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return stock_institutional_investors_wide

    def taiwan_stock_institutional_investors_total(
        self, start_date: str, end_date: str = "", timeout: int = None
    ) -> pd.DataFrame:
        """get 整體三大市場法人買賣表
        :param start_date (str): 起始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 整體三大市場法人買賣表 TaiwanStockTotalInstitutionalInvestors
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column buy (int): 買進
        :rtype column name (str): 種類
        :rtype column sell (int): 賣出
        """
        stock_institutional_investors_total = self.get_data(
            dataset=Dataset.TaiwanStockTotalInstitutionalInvestors,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
        )
        return stock_institutional_investors_total

    def taiwan_stock_institutional_investors_total_tpex(
        self, start_date: str, end_date: str = "", timeout: int = None
    ) -> pd.DataFrame:
        """get 上櫃整體市場三大法人買賣表
        資料區間 2007-01-02 起, 統計範圍為上櫃有價證券(含上櫃股票、權證、
        ETF、ETN、TDR、受益證券, 不含可轉債), 單位: 元。
        各時期可用的 name 不同:
        2007-01-02 ~ 2014-11-28: Foreign_Investor, Investment_Trust,
        Dealer, total;
        2014-12-01 起自營商拆為 Dealer_self, Dealer_Hedging(不再有 Dealer);
        2018-01-15 起增加 Foreign_Dealer_Self。
        total 不含外資自營商(Foreign_Dealer_Self 已計入自營商)。
        欄位與上市版 TaiwanStockTotalInstitutionalInvestors 相同, 可直接合併。

        :param start_date (str): 起始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 上櫃整體市場三大法人買賣表 TaiwanStockTotalInstitutionalInvestorsTPEx
        :rtype pd.DataFrame
        :rtype column name (str): 種類
        :rtype column buy (int): 買進(元)
        :rtype column sell (int): 賣出(元)
        :rtype column date (str): 日期
        """
        stock_institutional_investors_total_tpex = self.get_data(
            dataset=Dataset.TaiwanStockTotalInstitutionalInvestorsTPEx,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
        )
        return stock_institutional_investors_total_tpex

    def taiwan_stock_shareholding(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 外資持股表
        :param stock_id (str): 股票代號("2330")
        :param start_date (str): 起始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 外資持股表 TaiwanStockShareholding
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column stock_id (str): 股票代碼
        :rtype column stock_name (str): 股票名稱
        :rtype column InternationalCode (str): 國際股票編碼
        :rtype column ForeignInvestmentRemainingShares (int): 外資尚可投資股數
        :rtype column ForeignInvestmentShares (int): 外資持有股數
        :rtype column ForeignInvestmentRemainRatio (float): 外資尚可投資比例
        :rtype column ForeignInvestmentSharesRatio (float): 外資持股比例
        :rtype column ForeignInvestmentUpperLimitRatio (float): 外資投資上限
        :rtype column ChineseInvestmentUpperLimitRatio (float): 陸資投資上限
        :rtype column NumberOfSharesIssued (int): 發行股數
        :rtype column RecentlyDeclareDate (str): 最近一次異動申報日期
        :rtype column note (str): 註
        """
        stock_shareholding = self.get_data(
            dataset=Dataset.TaiwanStockShareholding,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return stock_shareholding

    def taiwan_stock_holding_shares_per(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 股權持股分級表
        :param stock_id (str): 股票代號("2330")
        :param start_date (str): 起始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 股權持股分級表 TaiwanStockHoldingSharesPer
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column stock_id (str): 股票代碼
        :rtype column HoldingSharesLevel (str): 持股分級
        :rtype column people (int): 人數
        :rtype column percent (float): 比例
        :rtype column unit (int): 股數
        """
        stock_shareholding_class = self.get_data(
            dataset=Dataset.TaiwanStockHoldingSharesPer,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return stock_shareholding_class

    def taiwan_stock_securities_lending(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 借券成交明細
        :param stock_id (str): 股票代號("2330")
        :param start_date (str): 起始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 借券成交明細 TaiwanStockSecuritiesLending
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column stock_id (str): 股票代碼
        :rtype column transaction_type (str): 交易方式
        :rtype column volume (int): 成交量
        :rtype column fee_rate (float): 成交費率
        :rtype column close (float): 收盤價
        :rtype column original_return_date (str): 約定還券日期
        :rtype column original_lending_period (int): 約定借券天數
        """
        stock_securities_lending = self.get_data(
            dataset=Dataset.TaiwanStockSecuritiesLending,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return stock_securities_lending

    def taiwan_daily_short_sale_balances(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 借券成交明細
        :param stock_id (str): 股票代號("2330")
        :param start_date (str): 起始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 融券借券賣出 TaiwanDailyShortSaleBalances
        :rtype pd.DataFrame
        :rtype column stock_id (str): 股票代碼
        :rtype column MarginShortSalesPreviousDayBalance (int): 前日餘額(融券)
        :rtype column MarginShortSalesShortSales (int): 賣出(融券)
        :rtype column MarginShortSalesShortCovering (int): 買進(融券)
        :rtype column MarginShortSalesStockRedemption (int): 現券(融券)
        :rtype column MarginShortSalesCurrentDayBalance (int): 今日餘額(融券)
        :rtype column MarginShortSalesQuota (int): 限額(融券)
        :rtype column SBLShortSalesPreviousDayBalance (int): 前日餘額(借券賣出)
        :rtype column SBLShortSalesShortSales (int): 賣出(借券賣出)
        :rtype column SBLShortSalesReturns (int): 還券(借券賣出)
        :rtype column SBLShortSalesAdjustments (int): 當日調整(借券賣出)
        :rtype column SBLShortSalesCurrentDayBalance (int): 當日餘額(借券賣出)
        :rtype column SBLShortSalesQuota (int): 限額(借券賣出)
        :rtype column SBLShortSalesShortCovering (int): 庫存異動(借券賣出)
        :rtype column date (str): 日期
        """
        short_sale_balances = self.get_data(
            dataset=Dataset.TaiwanDailyShortSaleBalances,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return short_sale_balances

    def taiwan_stock_cash_flows_statement(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 現金流量表
        :param stock_id (str): 股票代號("2330")
        :param start_date (str): 起始日期: "2018-03-31" or "2021-Q1"
        :param end_date (str): 結束日期 "2021-06-30" or "2021-Q2"
        :param timeout (int): timeout seconds, default None

        :return: 現金流量表 TaiwanStockCashFlowsStatement
        :rtype pd.DataFrame
        :rtype column date (str): 財報期間截止日，非公告日
        :rtype column stock_id (str): 股票代碼
        :rtype column type (str): 類別
        :rtype column value (float): 數值
        :rtype column origin_name (str): 原始名稱
        """
        stock_cash_flows_statement = self.get_data(
            dataset=Dataset.TaiwanStockCashFlowsStatement,
            data_id=stock_id,
            start_date=str(pd.Period(start_date).asfreq("D", "end")),
            end_date=(
                str(pd.Period(end_date).asfreq("D", "end")) if end_date else ""
            ),
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return stock_cash_flows_statement

    def taiwan_stock_financial_statement(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 綜合損益表
        :param stock_id (str): 股票代號("2330")
        :param start_date (str): 起始日期: "2018-03-31" or "2021-Q1"
        :param end_date (str): 結束日期 "2021-06-30" or "2021-Q2"
        :param timeout (int): timeout seconds, default None

        :return: 綜合損益表 TaiwanStockFinancialStatements
        :rtype pd.DataFrame
        :rtype column date (str): 財報期間截止日，非公告日
        :rtype column stock_id (str): 股票代碼
        :rtype column type (str): 類別
        :rtype column value (float): 數值
        :rtype column origin_name (str): 原始名稱
        """
        stock_financial_statement = self.get_data(
            dataset=Dataset.TaiwanStockFinancialStatements,
            data_id=stock_id,
            start_date=str(pd.Period(start_date).asfreq("D", "end")),
            end_date=(
                str(pd.Period(end_date).asfreq("D", "end")) if end_date else ""
            ),
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return stock_financial_statement

    def taiwan_stock_balance_sheet(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 資產負債表
        :param stock_id (str): 股票代號("2330")
        :param start_date (str): 起始日期: "2018-03-31" or "2021-Q1"
        :param end_date (str): 結束日期 "2021-06-30" or "2021-Q2"
        :param timeout (int): timeout seconds, default None

        :return: 資產負債表 TaiwanStockBalanceSheet
        :rtype pd.DataFrame
        :rtype column date (str): 財報期間截止日，非公告日
        :rtype column stock_id (str): 股票代碼
        :rtype column type (str): 類別
        :rtype column value (float): 數值
        :rtype column origin_name (str): 原始名稱
        """
        stock_balance_sheet = self.get_data(
            dataset=Dataset.TaiwanStockBalanceSheet,
            data_id=stock_id,
            start_date=str(pd.Period(start_date).asfreq("D", "end")),
            end_date=(
                str(pd.Period(end_date).asfreq("D", "end")) if end_date else ""
            ),
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return stock_balance_sheet

    def taiwan_stock_financial_report_file_download(
        self,
        stock_id: str,
        year: int,
        quarter: int,
        report_category: str,
        timeout: int = None,
    ) -> bytes:
        """下載台股財報與年報 PDF（Sponsor Pro）

        一次下載一個檔案（指定 stock_id + year + quarter + report_category），
        回傳檔案內容 bytes。檔案多為 PDF，少數 2013 年財報為 Word 檔（.doc）。
        - financial_report（財務報告書）：quarter 1~4 皆有，
          quarter 4 為年度財報
        - annual_report（股東會年報）：只有 quarter=4
        財報收中文合併財報，無子公司的公司收中文個別財報；不含個體財報與
        英文版。不是財報數字；財報數字請用 taiwan_stock_financial_statement /
        taiwan_stock_balance_sheet / taiwan_stock_cash_flows_statement。
        資料區間：財報 2013 Q1 ~ now（每季）、年報 2013 ~ now（每年）。
        部分年報 PDF 的文字層可能亂碼或殘缺（來源檔本身如此），
        需要文字時可能要 OCR。

        該期沒有該檔案時，API 回 HTTP 404，SDK 不重試、直接丟出 Exception，
        訊息開頭為 "Final response status: 404"；權限不足或參數不合法
        （HTTP 400）同樣丟 Exception，訊息帶對應狀態碼。
        參數不合法時 SDK 端先丟 ValueError，不打 API。

        存檔範例:
            content = api.taiwan_stock_financial_report_file_download(
                stock_id="2330",
                year=2025,
                quarter=4,
                report_category="annual_report",
            )
            path = "2330_2025-12-31_annual_report.pdf"
            open(path, "wb").write(content)

        逐年逐季下載範例（跳過沒有檔案的期別）:
            quarter_end = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
            for year in range(2023, 2026):
                for quarter in (1, 2, 3, 4):
                    categories = ["financial_report"]
                    if quarter == 4:
                        categories.append("annual_report")
                    for report_category in categories:
                        try:
                            content = (
                                api.taiwan_stock_financial_report_file_download(
                                    stock_id="2330",
                                    year=year,
                                    quarter=quarter,
                                    report_category=report_category,
                                )
                            )
                        except Exception as error:
                            if "status: 404" in str(error):
                                continue  # 該期沒有檔案
                            raise
                        path = (
                            f"2330_{year}-{quarter_end[quarter]}_"
                            f"{report_category}.pdf"
                        )
                        open(path, "wb").write(content)

        :param stock_id (str): 股票代號("2330")，必填
        :param year (int): 西元年(2025)，必填
        :param quarter (int): 季別，只能 1~4，必填
        :param report_category (str): 報告類別，必填，
            financial_report（財務報告書）或 annual_report（股東會年報）；
            annual_report 只有 quarter=4
        :param timeout (int): timeout seconds, default None

        :return: 檔案內容
        :rtype bytes
        """
        if isinstance(quarter, bool) or quarter not in (1, 2, 3, 4):
            raise ValueError(
                f"quarter 只能是 1~4 (quarter must be 1, 2, 3 or 4), "
                f"got {quarter!r}"
            )
        if report_category not in ("financial_report", "annual_report"):
            raise ValueError(
                "report_category 只能是 financial_report 或 annual_report "
                "(report_category must be 'financial_report' or "
                f"'annual_report'), got {report_category!r}"
            )
        if report_category == "annual_report" and quarter != 4:
            raise ValueError(
                "annual_report 只有 quarter=4 "
                f"(annual_report is only available for quarter 4), "
                f"got quarter={quarter!r}"
            )
        return self.get_storage_object_content(
            params={
                "dataset": Dataset.TaiwanStockFinancialReportFile,
                "data_id": stock_id,
                "year": int(year),
                "quarter": int(quarter),
                "report_category": report_category,
            },
            timeout=timeout,
        )

    def taiwan_stock_dividend(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """股利政策表
        :param stock_id (str): 股票代號("2330")
        :param start_date (str): 起始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 股利政策表 TaiwanStockDividend
        :rtype pd.DataFrame
        :rtype column date (str): 權利分派基準日
        :rtype column stock_id (str): 股票代碼
        :rtype column year (str): 股利所屬年度
        :rtype column StockEarningsDistribution (float): 股票股利:盈餘轉增資配股
        :rtype column StockStatutorySurplus (float): 股票股利:法定盈餘公積資本公積轉增資配股
        :rtype column StockExDividendTradingDate (str): 除權交易日
        :rtype column TotalEmployeeStockDividend (float): 員工配股
        :rtype column TotalEmployeeStockDividendAmount (float): 員工配股金額
        :rtype column RatioOfEmployeeStockDividendOfTotal (float): 配股總股數佔盈餘配股總股數之比例
        :rtype column RatioOfEmployeeStockDividend (float): 員工紅利配股率
        :rtype column CashEarningsDistribution (float): 現金股利:盈餘轉增資配股
        :rtype column CashStatutorySurplus (float): 現金股利:法定盈餘公積資本公積轉增資配股
        :rtype column CashExDividendTradingDate (str): 除息交易日
        :rtype column CashDividendPaymentDate (str): 現金股利發放日
        :rtype column TotalEmployeeCashDividend (float): 員工紅利總金額
        :rtype column TotalNumberOfCashCapitalIncrease (float): 現金增資總股數
        :rtype column CashIncreaseSubscriptionRate (float): 現金增資認股比率
        :rtype column CashIncreaseSubscriptionpRrice (float): 現金增資認購價
        :rtype column RemunerationOfDirectorsAndSupervisors (float): 董監酬勞
        :rtype column ParticipateDistributionOfTotalShares (float): 參加分派總股數
        :rtype column AnnouncementDate (str): 公告日期
        :rtype column AnnouncementTime (str): 公告時間
        """
        stock_dividend = self.get_data(
            dataset=Dataset.TaiwanStockDividend,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return stock_dividend

    def taiwan_stock_dividend_result(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 除權除息結果表
        :param stock_id (str): 股票代號("2330")
        :param start_date (str): 起始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 除權除息結果表 TaiwanStockDividendResult
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column stock_id (str): 股票代碼
        :rtype column before_price (float): 除權息前收盤價
        :rtype column after_price (float): 除權息後收盤價
        :rtype column stock_and_cache_dividend (float): 權息值
        :rtype column stock_or_cache_dividend (str): 權/息
        :rtype column max_price (float): 漲停價格
        :rtype column min_price (float): 跌停價格
        :rtype column open_price (float): 開盤價
        :rtype column reference_price (float): 減除股利參考價
        """
        stock_dividend_result = self.get_data(
            dataset=Dataset.TaiwanStockDividendResult,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return stock_dividend_result

    def taiwan_stock_month_revenue(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 月營收表
        `start_date` / `end_date` are interpreted as the **reporting month**
        (both the "2021-01-01" and "2021-1M" forms; the day part is ignored,
        and both endpoints are inclusive). The returned `date` is normalized by
        the SDK to the first day of the *following* month, so do not pass the
        shifted value back in as a bound. It is not the announcement time.
        :param stock_id (str): 股票代號("2330")
        :param start_date (str): 起始營收月份: "2018-02-01" or "2021-1M"
        :param end_date (str): 結束營收月份 "2021-03-01" or "2021-2M"
        :param timeout (int): timeout seconds, default None

        :return: 月營收表 TaiwanStockMonthRevenue
        :rtype pd.DataFrame
        :rtype column date (str): 營收月份的次月一日，非實際公告時間
        :rtype column stock_id (str): 股票代碼
        :rtype column country (str): 國家
        :rtype column revenue (int): 營收
        :rtype column revenue_month (int): 營收月份
        :rtype column revenue_year (int): 營收年份
        :rtype column create_time (str): 資料建立時間，歷史資料幾乎皆為空，且不等於公告時間
        """
        stock_month_revenue = self.get_data(
            dataset=Dataset.TaiwanStockMonthRevenue,
            data_id=stock_id,
            start_date=str(
                (
                    pd.Period(start_date).asfreq("M") + pd.offsets.MonthEnd(1)
                ).asfreq("D", "start")
            ),
            end_date=(
                str(
                    (
                        pd.Period(end_date).asfreq("M") + pd.offsets.MonthEnd(1)
                    ).asfreq("D", "start")
                )
                if end_date
                else ""
            ),
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return stock_month_revenue

    def taiwan_stock_market_value_weight(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 台股市值比重表
        :param stock_id (str): 股票代號("2330")
        :param start_date (str): 起始日期: "2018-02-01"
        :param end_date (str): 結束日期 "2021-03-01"
        :param timeout (int): timeout seconds, default None

        :return: 市值比重表 TaiwanStockMarketValueWeight
        :rtype pd.DataFrame
        :rtype column rank (int): 排名
        :rtype column stock_id (str): 股票代碼
        :rtype column stock_name (str): 股票名稱
        :rtype column weight_per (float): 權重百分比
        :rtype column date (str): 日期
        :rtype column type (str): 上市(twse)/上櫃(tpex)
        """
        stock_market_value_weight = self.get_data(
            dataset=Dataset.TaiwanStockMarketValueWeight,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return stock_market_value_weight

    def taiwan_futopt_tick_info(self, timeout: int = None) -> pd.DataFrame:
        """get 期貨, 選擇權即時報價總覽
        :param timeout (int): timeout seconds, default None

        :return: 期貨, 選擇權即時報價總覽 TaiwanFutOptTickInfo
        :rtype pd.DataFrame
        :rtype column code (str): 代碼
        :rtype column callput (str): 買賣權
        :rtype column date (str): 日期
        :rtype column name (str): 名稱
        :rtype column listing_date (str): 上市日
        :rtype column update_date (str): 更新日期
        :rtype column expire_price (float): 履約價
        """
        futopt_tick_info = self.get_data(
            dataset=Dataset.TaiwanFutOptTickInfo, timeout=timeout
        )
        return futopt_tick_info

    def taiwan_futopt_tick_realtime(
        self, data_id: str, timeout: int = None
    ) -> pd.DataFrame:
        """get 期貨, 選擇權即時報價
        :param data_id: 期貨、選擇權代碼("TXFL1")
        :param timeout (int): timeout seconds, default None

        :return: 期貨, 選擇權即時報價 TaiwanFutOptTick
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column Time (str): 時間
        :rtype column Close (List[float]): 成交價
        :rtype column Volume (List[int]): 成交量
        :rtype column futopt_id (str): 期貨選擇權代碼
        :rtype column TickType (int): 成交種類
        """
        futopt_tick = self.get_data(
            dataset=Dataset.TaiwanFutOptTick, data_id=data_id, timeout=timeout
        )
        return futopt_tick

    def taiwan_futopt_daily_info(self, timeout: int = None) -> pd.DataFrame:
        """get 期貨, 選擇權日成交資訊總覽
        :param timeout (int): timeout seconds, default None

        :return: 期貨, 選擇權日成交資訊總覽 TaiwanFutOptDailyInfo
        :rtype pd.DataFrame
        :rtype column code (str): 商品代碼
        :rtype column type (str): 種類
        """
        futopt_daily_info = self.get_data(
            dataset=Dataset.TaiwanFutOptDailyInfo, timeout=timeout
        )
        return futopt_daily_info

    def taiwan_futures_daily(
        self,
        futures_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        futures_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 期貨日成交資訊
        :param futures_id: 期貨代號("TX")
        :param start_date (str): 起始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 期貨日成交資訊 TaiwanFuturesDaily
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column future_id (str): 期貨代碼
        :rtype column contract_date (str): 到期月份
        :rtype column open (float): 開盤價
        :rtype column max (float): 最高價
        :rtype column min (float): 最低價
        :rtype column close (float): 收盤價
        :rtype column spread (float): 漲跌幅
        :rtype column spread_per (float): 漲跌幅比例
        :rtype column volume (int): 成交量
        :rtype column settlement_price (float): 結算價
        :rtype column open_interest (int): 未沖銷契約量
        :rtype column trading_session (str): 交易時段
        :rtype column best_bid (float): 最後最佳買價，0 代表該時段收盤時沒有報價；
            價差合約的報價可能為負數或 0
        :rtype column best_ask (float): 最後最佳賣價，0 代表該時段收盤時沒有報價；
            價差合約的報價可能為負數或 0
        """
        futures_daily = self.get_data(
            dataset=Dataset.TaiwanFuturesDaily,
            data_id=futures_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=futures_id_list,
        )
        return futures_daily

    def taiwan_futures_kbar(
        self,
        futures_id: str = "",
        date: str = "",
        timeout: int = None,
        use_object: bool = False,
        period: typing.Union[int, str] = "1min",
    ) -> pd.DataFrame:
        """get 期貨分K資料
        :param futures_id: 期貨代號("TX")
        :param date (str): 日期("2024-01-02")
        :param timeout (int): timeout seconds, default None
        :param use_object (bool): 是否透過 signed URL 下載整日 parquet 資料物件,
            設為 True 時忽略 futures_id 參數, default False
        :param period (int | str): K 線週期, default "1min" (原始 1 分 K)。
            可帶 "5min", "10min", "15min", "30min", "60min", "1h"
            或分鐘數 (e.g. 15)。5 / 10 / 15 / 30 / 60 分由 API 直接回傳合成
            結果; 其他分鐘數 (e.g. 45) 與 use_object=True 時於本機由 1 分 K
            重取樣, 兩者規則相同。minute 為 K 棒起始時間, 一般盤從 08:45、
            盤後盤從 15:00 對齊, 13:45 / 05:00 收盤那一分鐘併入最後一根,
            規則詳見 FinMind.utility.kbar.resample_kbar

        :return: 期貨分K TaiwanFuturesKBar
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column futures_id (str): 期貨代碼
        :rtype column contract_date (str): 到期月份
        :rtype column minute (str): 分鐘時間
        :rtype column open (float): 開盤價
        :rtype column high (float): 最高價
        :rtype column low (float): 最低價
        :rtype column close (float): 收盤價
        :rtype column volume (int): 成交量
        """
        minutes = parse_kbar_period(period)
        if use_object:
            futures_kbar = self.get_object(
                dataset=Dataset.TaiwanFuturesKBar,
                date=date,
                timeout=timeout,
            )
            return resample_kbar(futures_kbar, minutes)
        self._require_data_id(
            Dataset.TaiwanFuturesKBar, "futures_id", futures_id
        )
        api_period = kbar_api_period(minutes)
        futures_kbar = self.get_data(
            dataset=Dataset.TaiwanFuturesKBar,
            data_id=futures_id,
            start_date=date,
            end_date=date,
            timeout=timeout,
            extra_params=_kbar_extra_params(api_period),
        )
        if api_period:
            return futures_kbar
        return resample_kbar(futures_kbar, minutes)

    def taiwan_option_daily(
        self,
        option_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        option_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 選擇權日成交資訊
        :param option_id: 選擇權代號("TXO")
        :param start_date (str): 起始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 選擇權日成交資訊 TaiwanOptionDaily
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column option_id (str): 選擇權代碼
        :rtype column contract_date (str): 到期月份
        :rtype column strike_price (float): 履約價
        :rtype column call_put (str): 買賣權
        :rtype column open (float): 開盤價
        :rtype column max (float): 最高價
        :rtype column min (float): 最低價
        :rtype column close (float): 收盤價
        :rtype column volume (int): 成交量
        :rtype column settlement_price (float): 結算價
        :rtype column open_interest (int): 未平倉合約
        :rtype column trading_session (str): 交易時段
        :rtype column best_bid (float): 最後最佳買價，0 代表該時段收盤時沒有報價
        :rtype column best_ask (float): 最後最佳賣價，0 代表該時段收盤時沒有報價
        """
        option_daily = self.get_data(
            dataset=Dataset.TaiwanOptionDaily,
            data_id=option_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=option_id_list,
        )
        return option_daily

    def taiwan_futures_open_interest_large_traders(
        self,
        futures_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        futures_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 期貨大額交易人未沖銷部位
        :param futures_id: 期貨代號("TJF")
        :param start_date (str): 起始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 期貨大額交易人未沖銷部位 TaiwanFuturesOpenInterestLargeTraders
        :rtype pd.DataFrame
        :rtype column name (str): 商品名稱
        :rtype column contract_type (str): 到期月份
        :rtype column buy_top5_trader_open_interest (float): 買方前五大交易人合計部位數
        :rtype column buy_top5_trader_open_interest_per (float): 買方前五大交易人合計百分比
        :rtype column buy_top10_trader_open_interest (float): 買方前十大交易人合計部位數
        :rtype column buy_top10_trader_open_interest_per (float): 買方前十大交易人合計百分比
        :rtype column sell_top5_trader_open_interest (float): 賣方前五大交易人合計部位數
        :rtype column sell_top5_trader_open_interest_per (float): 賣方前五大交易人合計百分比
        :rtype column sell_top10_trader_open_interest (float): 賣方前十大交易人合計部位數
        :rtype column sell_top10_trader_open_interest_per (float): 賣方前十大交易人合計百分比
        :rtype column market_open_interest (int): 全市場未沖銷部位數
        :rtype column buy_top5_specific_open_interest (float): 買方前五大特定法人合計部位數
        :rtype column buy_top5_specific_open_interest_per (float): 買方前五大特定法人合計百分比
        :rtype column buy_top10_specific_open_interest (float): 買方前十大特定法人合計部位數
        :rtype column buy_top10_specific_open_interest_per (float): 買方前十大特定法人合計百分比
        :rtype column sell_top5_specific_open_interest (float): 賣方前五大特定法人合計部位數
        :rtype column sell_top5_specific_open_interest_per (float): 賣方前五大特定法人合計百分比
        :rtype column sell_top10_specific_open_interest (float): 賣方前十大特定法人合計部位數
        :rtype column sell_top10_specific_open_interest_per (float): 賣方前十大特定法人合計百分比
        :rtype column date (str): 日期
        :rtype column futures_id (str): 期貨代碼
        """
        futures_open_interest_large_traders = self.get_data(
            dataset=Dataset.TaiwanFuturesOpenInterestLargeTraders,
            data_id=futures_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=futures_id_list,
        )
        return futures_open_interest_large_traders

    def taiwan_option_open_interest_large_traders(
        self,
        option_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        option_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 選擇權大額交易人未沖銷部位
        :param option_id: 期貨代號("CA")
        :param start_date (str): 起始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 選擇權大額交易人未沖銷部位 TaiwanOptionOpenInterestLargeTraders
        :rtype column contract_type (str): 到期月份
        :rtype column buy_top5_trader_open_interest (float): 買方前五大交易人合計部位數
        :rtype column buy_top5_trader_open_interest_per (float): 買方前五大交易人合計百分比
        :rtype column buy_top10_trader_open_interest (float): 買方前十大交易人合計部位數
        :rtype column buy_top10_trader_open_interest_per (float): 買方前十大交易人合計百分比
        :rtype column sell_top5_trader_open_interest (float): 賣方前五大交易人合計部位數
        :rtype column sell_top5_trader_open_interest_per (float): 賣方前五大交易人合計百分比
        :rtype column sell_top10_trader_open_interest (float): 賣方前十大交易人合計部位數
        :rtype column sell_top10_trader_open_interest_per (float): 賣方前十大交易人合計百分比
        :rtype column market_open_interest (int): 全市場未沖銷部位數
        :rtype column buy_top5_specific_open_interest (float): 買方前五大特定法人合計部位數
        :rtype column buy_top5_specific_open_interest_per (float): 買方前五大特定法人合計百分比
        :rtype column buy_top10_specific_open_interest (float): 買方前十大特定法人合計部位數
        :rtype column buy_top10_specific_open_interest_per (float): 買方前十大特定法人合計百分比
        :rtype column sell_top5_specific_open_interest (float): 賣方前五大特定法人合計部位數
        :rtype column sell_top5_specific_open_interest_per (float): 賣方前五大特定法人合計百分比
        :rtype column sell_top10_specific_open_interest (float): 賣方前十大特定法人合計部位數
        :rtype column sell_top10_specific_open_interest_per (float): 賣方前十大特定法人合計百分比
        :rtype column date (str): 日期
        :rtype column put_call (str): 買賣權
        :rtype column name (str): 商品名稱
        :rtype column option_id (str): 選擇權代碼
        """
        option_open_interest_large_traders = self.get_data(
            dataset=Dataset.TaiwanOptionOpenInterestLargeTraders,
            data_id=option_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=option_id_list,
        )
        return option_open_interest_large_traders

    def taiwan_futures_tick(
        self,
        futures_id: str = "",
        date: str = "",
        timeout: int = None,
        use_object: bool = False,
    ) -> pd.DataFrame:
        """get 期貨交易明細表, 資料量超過10萬筆, 需等一段時間
        :param futures_id: 期貨代號("TX")
        :param date (str): 日期("2018-01-01")
        :param timeout (int): timeout seconds, default None
        :param use_object (bool): 是否透過 signed URL 下載整日 parquet 資料物件,
            設為 True 時忽略 futures_id, use_async 參數, default False

        :return: 期貨交易明細表 TaiwanFuturesTick
        :rtype pd.DataFrame
        :rtype column contract_date (str): 到期月份
        :rtype column date (str): 日期
        :rtype column futures_id (str): 期貨代碼
        :rtype column price (float): 成交價
        :rtype column volume (int): 成交量
        """
        if use_object:
            return self.get_object(
                dataset=Dataset.TaiwanFuturesTick,
                date=date,
                timeout=timeout,
            )
        self._require_data_id(
            Dataset.TaiwanFuturesTick, "futures_id", futures_id
        )
        futures_tick = self.get_data(
            dataset=Dataset.TaiwanFuturesTick,
            data_id=futures_id,
            start_date=date,
            timeout=timeout,
        )
        return futures_tick

    def taiwan_futures_spread_tick(
        self,
        futures_id: str = "",
        date: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 期貨價差每筆成交資料, 資料量大, 單次請求只提供一天資料
        :param futures_id: 價差商品代號("CAF")
        :param date (str): 日期("2026-06-09")
        :param timeout (int): timeout seconds, default None

        :return: 期貨價差每筆成交資料 TaiwanFuturesSpreadTick
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column time (str): 時間
        :rtype column futures_id (str): 期貨代碼
        :rtype column contract_date (str): 到期月份(近月/遠月)
        :rtype column price (float): 價差成交價
        :rtype column volume (int): 成交量
        :rtype column near_price (float): 近月價格
        :rtype column far_price (float): 遠月價格
        :rtype column spread_to_spread (int): 是否價差對價差成交
        """
        futures_spread_tick = self.get_data(
            dataset=Dataset.TaiwanFuturesSpreadTick,
            data_id=futures_id,
            start_date=date,
            timeout=timeout,
        )
        return futures_spread_tick

    def taiwan_option_tick(
        self,
        option_id: str = "",
        date: str = "",
        timeout: int = None,
        use_async: bool = False,
        option_id_list: typing.List[str] = None,
        use_object: bool = False,
    ) -> pd.DataFrame:
        """get 選擇權交易明細表, 資料量超過10萬筆, 需等一段時間
        :param option_id: 選擇權代號("TXO")
        :param date (str): 日期("2018-01-01")
        :param timeout (int): timeout seconds, default None
        :param use_object (bool): 是否透過 signed URL 下載整日 parquet 資料物件,
            設為 True 時忽略 option_id, option_id_list, use_async 參數, default False

        :return: 選擇權交易明細表 TaiwanOptionTick
        :rtype pd.DataFrame
        :rtype column ExercisePrice (float): 履約價
        :rtype column PutCall (str): 買賣權
        :rtype column contract_date (str): 到期月份
        :rtype column date (str): 日期
        :rtype column option_id (str): 選擇權代碼
        :rtype column price (float): 成交價
        :rtype column volume (int): 成交量
        """
        if use_object:
            return self.get_object(
                dataset=Dataset.TaiwanOptionTick,
                date=date,
                timeout=timeout,
            )
        self._require_data_id(
            Dataset.TaiwanOptionTick, "option_id", option_id, option_id_list
        )
        option_tick = self.get_data(
            dataset=Dataset.TaiwanOptionTick,
            data_id=option_id,
            start_date=date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=option_id_list,
        )
        return option_tick

    def taiwan_futures_institutional_investors(
        self,
        futures_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        futures_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 期貨三大法人買賣
        :param futures_id: 期貨代號("TX")
        :param start_date (str): 起始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 期貨三大法人買賣 TaiwanFuturesInstitutionalInvestors
        :rtype pd.DataFrame
        :rtype column name (str): 商品名稱
        :rtype column date (str): 日期
        :rtype column institutional_investors (str): 身分別
        :rtype column long_deal_volume (int): 多方口數
        :rtype column long_deal_amount (int): 多方契約金額
        :rtype column short_deal_volume (int): 空方口數
        :rtype column short_deal_amount (int): 空方契約金額
        :rtype column long_open_interest_balance_volume (int): 多方未平倉口數
        :rtype column long_open_interest_balance_amount (int): 多方未平倉契約金額
        :rtype column short_open_interest_balance_volume (int): 空方未平倉口數
        :rtype column short_open_interest_balance_amount (int): 空方未平倉契約金額
        """
        futures_institutional_investors = self.get_data(
            dataset=Dataset.TaiwanFuturesInstitutionalInvestors,
            data_id=futures_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=futures_id_list,
        )
        return futures_institutional_investors

    def taiwan_option_institutional_investors(
        self,
        option_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        option_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 選擇權三大法人買賣
        :param option_id: 選擇權代號("TXO")
        :param start_date (str): 起始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 選擇權三大法人買賣 TaiwanOptionInstitutionalInvestors
        :rtype pd.DataFrame
        :rtype column name (str): 商品名稱
        :rtype column date (str): 日期
        :rtype column institutional_investors (str): 身分別
        :rtype column long_deal_volume (int): 多方口數
        :rtype column long_deal_amount (int): 多方契約金額
        :rtype column short_deal_volume (int): 空方口數
        :rtype column short_deal_amount (int): 空方契約金額
        :rtype column long_open_interest_balance_volume (int): 多方未平倉口數
        :rtype column long_open_interest_balance_amount (int): 多方未平倉契約金額
        :rtype column short_open_interest_balance_volume (int): 空方未平倉口數
        :rtype column short_open_interest_balance_amount (int): 空方未平倉契約金額
        """
        option_institutional_investors = self.get_data(
            dataset=Dataset.TaiwanOptionInstitutionalInvestors,
            data_id=option_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=option_id_list,
        )
        return option_institutional_investors

    def taiwan_futures_institutional_investors_after_hours(
        self,
        futures_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        futures_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 期貨夜盤三大法人買賣
        :param futures_id: 期貨代號("TX")
        :param start_date (str): 起始日期("2021-10-12")
        :param end_date (str): 結束日期("2023-11-12")
        :param timeout (int): timeout seconds, default None

        :return: 期貨夜盤三大法人買賣 TaiwanFuturesInstitutionalInvestorsAfterHours
        :rtype pd.DataFrame
        :rtype column name (str): 商品名稱
        :rtype column date (str): 日期
        :rtype column institutional_investors (str): 身分別
        :rtype column long_deal_volume (int): 多方口數
        :rtype column long_deal_amount (int): 多方契約金額
        :rtype column short_deal_volume (int): 空方口數
        :rtype column short_deal_amount (int): 空方契約金額
        """
        futures_institutional_investors_after_hours = self.get_data(
            dataset=Dataset.TaiwanFuturesInstitutionalInvestorsAfterHours,
            data_id=futures_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=futures_id_list,
        )
        return futures_institutional_investors_after_hours

    def taiwan_option_institutional_investors_after_hours(
        self,
        option_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        option_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 選擇權夜盤三大法人買賣
        :param option_id: 選擇權代號("TXO")
        :param start_date (str): 起始日期("2021-10-12")
        :param end_date (str): 結束日期("2023-11-12")
        :param timeout (int): timeout seconds, default None

        :return: 選擇權夜盤三大法人買賣 TaiwanOptionInstitutionalInvestorsAfterHours
        :rtype pd.DataFrame
        :rtype column name (str): 商品名稱
        :rtype column date (str): 日期
        :rtype column institutional_investors (str): 身分別
        :rtype column long_deal_volume (int): 多方口數
        :rtype column long_deal_amount (int): 多方契約金額
        :rtype column short_deal_volume (int): 空方口數
        :rtype column short_deal_amount (int): 空方契約金額
        """
        option_institutional_investors_after_hours = self.get_data(
            dataset=Dataset.TaiwanOptionInstitutionalInvestorsAfterHours,
            data_id=option_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=option_id_list,
        )
        return option_institutional_investors_after_hours

    def taiwan_futures_dealer_trading_volume_daily(
        self,
        futures_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        futures_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 期貨各券商每日交易
        :param futures_id: 期貨代號("TX")
        :param start_date (str): 起始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 期貨各券商每日交易 TaiwanFuturesDealerTradingVolumeDaily
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column dealer_code (str): 期貨商代碼
        :rtype column dealer_name (str): 期貨商名稱
        :rtype column futures_id (str): 期貨代碼
        :rtype column volume (int): 成交量
        :rtype column is_after_hour (str): 盤後交易
        """
        futures_dealer_trading_volume_daily = self.get_data(
            dataset=Dataset.TaiwanFuturesDealerTradingVolumeDaily,
            data_id=futures_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=futures_id_list,
        )
        return futures_dealer_trading_volume_daily

    def taiwan_option_dealer_trading_volume_daily(
        self,
        option_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        option_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 選擇權各券商每日交易
        :param option_id: 選擇權代號("TXO")
        :param start_date (str): 起始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 選擇權各券商每日交易 TaiwanOptionDealerTradingVolumeDaily
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column dealer_code (str): 期貨商代碼
        :rtype column dealer_name (str): 期貨商名稱
        :rtype column option_id (str): 選擇權代碼
        :rtype column volume (int): 成交量
        :rtype column is_after_hour (str): 盤後交易
        """
        option_dealer_trading_volume_daily = self.get_data(
            dataset=Dataset.TaiwanOptionDealerTradingVolumeDaily,
            data_id=option_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=option_id_list,
        )
        return option_dealer_trading_volume_daily

    def taiwan_futures_final_settlement_price(
        self,
        futures_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        futures_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 期貨最後結算價
        :param futures_id: 期貨代號("TX")
        :param start_date (str): 起始日期("2024-01-01")
        :param end_date (str): 結束日期("2024-12-31")
        :param timeout (int): timeout seconds, default None

        :return: 期貨最後結算價 TaiwanFuturesFinalSettlementPrice
        :rtype pd.DataFrame
        :rtype column date (str): 到期日
        :rtype column contract_month (str): 契約月份
        :rtype column futures_type (str): 期貨類型
        :rtype column futures_id (str): 期貨代碼
        :rtype column futures_name (str): 期貨名稱
        :rtype column settlement_price (float): 最後結算價
        :rtype column underlying_code (str): 標的證券代號
        :rtype column notional_value (float): 約定標的物價值
        """
        futures_final_settlement_price = self.get_data(
            dataset=Dataset.TaiwanFuturesFinalSettlementPrice,
            data_id=futures_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=futures_id_list,
        )
        return futures_final_settlement_price

    def taiwan_futures_spread_trading(
        self,
        futures_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        futures_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 期貨價差行情表
        :param futures_id: 期貨代號("TX")
        :param start_date (str): 起始日期("2024-01-01")
        :param end_date (str): 結束日期("2024-12-31")
        :param timeout (int): timeout seconds, default None

        :return: 期貨價差行情表 TaiwanFuturesSpreadTrading
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column futures_id (str): 期貨代碼
        :rtype column contract_date (str): 到期月份
        :rtype column open (float): 開盤價
        :rtype column max (float): 最高價
        :rtype column min (float): 最低價
        :rtype column close (float): 收盤價
        :rtype column best_bid (float): 最佳買價
        :rtype column best_ask (float): 最佳賣價
        :rtype column historical_max (float): 歷史最高價
        :rtype column historical_min (float): 歷史最低價
        :rtype column spread_to_spread_volume (float): 價差對價差成交量
        :rtype column spread_to_single_volume (float): 價差對單式成交量
        :rtype column trading_session (str): 交易時段
        """
        futures_spread_trading = self.get_data(
            dataset=Dataset.TaiwanFuturesSpreadTrading,
            data_id=futures_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=futures_id_list,
        )
        return futures_spread_trading

    def taiwan_futures_basis(
        self,
        futures_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        futures_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 期貨標的價與基差（Backer、Sponsor 會員可用）
        Futures Underlying Price and Basis

        基差 basis = 標的收盤價 − 期貨結算價，
        基差率 basis_per = 基差 ÷ 標的收盤價 × 100（%）。
        市場口語的「正價差」（期貨高於現貨）時，basis 為負。
        現貨 13:30、期貨 13:45 收盤，基差包含這段時間的價格變動；
        需要同一時點比較時，可用分 K 自行計算。
        到期日的期貨結算價為最後結算價。

        涵蓋 TX、MTX、TMF、TE、ZEF、TF、ZFF、GTF、XIF、
        股票期貨（含 ETF）；不含調整契約（如 CD1）、價差組合、夜盤，
        以及國外指數、匯率、商品期貨。
        資料區間 1999-01-05 ~ now，各商品起始日不同：TX 1999-01-05；
        TE、TF 2005-01-03；GTF、XIF 2007-10-08；股票期貨 2010-01-25；
        其餘依商品上市日。
        標的或期貨沒有價格的日子沒有該列。

        :param futures_id (str): 期貨代號("TX")，
            不帶時只回傳 start_date 單日的全部期貨
        :param start_date (str): 起始日期("2026-12-01")
        :param end_date (str): 結束日期("2026-12-31")
        :param timeout (int): timeout seconds, default None
        :param use_async (bool): 是否使用非同步批次下載, default False
        :param futures_id_list (List[str]): 多個期貨代號，非同步批次下載

        :return: 期貨標的價與基差 TaiwanFuturesBasis
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column futures_id (str): 期貨代號
        :rtype column contract_date (str): 契約月份("202701", "202701W1")
        :rtype column underlying_id (str): 標的代號("TAIEX", "2330")
        :rtype column underlying_price (float): 標的收盤價（點數或新台幣元）
        :rtype column settlement_price (float): 期貨結算價（點數或新台幣元），
            到期日為最後結算價
        :rtype column basis (float): 基差，標的收盤價 − 期貨結算價
        :rtype column basis_per (float): 基差率（%），基差 ÷ 標的收盤價 × 100
        """
        futures_basis = self.get_data(
            dataset=Dataset.TaiwanFuturesBasis,
            data_id=futures_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=futures_id_list,
        )
        return futures_basis

    def taiwan_futures_block_trading_daily_report(
        self,
        futures_id: str = "",
        date: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 期貨鉅額交易買賣日報表（Backer、Sponsor 會員可用）
        Futures block trading daily report (by futures dealer)

        資料區間 2026-12-24 ~ now，單次請求只提供一天資料。
        每列是「一家期貨商在一個契約、一個價位」的合計，不是逐筆成交；
        同價位有多家買方或賣方時，無法得知誰和誰成交。
        期貨商代號 999 結尾、名稱帶「自營」的是期貨商自營；
        其餘不能視為期貨商自己的部位。
        沒有鉅額交易的日子沒有資料。

        :param futures_id (str): 期貨代號("TX")，不帶時回傳當日全部商品
        :param date (str): 日期("2026-12-24")
        :param timeout (int): timeout seconds, default None

        :return: 期貨鉅額交易買賣日報表 TaiwanFuturesBlockTradingDailyReport
        :rtype pd.DataFrame
        :rtype column date (str): 交易日期 Trading date
        :rtype column futures_id (str): 期貨代碼 Product code
        :rtype column contract_date (str): 契約月份("202701") Contract month
        :rtype column price (float): 成交價 Trade price
        :rtype column dealer_code (str): 期貨商代號("F002000") Dealer code
        :rtype column dealer_name (str): 期貨商名稱 Dealer name
        :rtype column buy (int): 買進口數 Buy volume (contracts)
        :rtype column sell (int): 賣出口數 Sell volume (contracts)
        :rtype column trading_session (str): 交易時段，
            position 一般時段、after_market 盤後時段
            Trading session (position: regular, after_market: after-hours)
        """
        futures_block_trading_daily_report = self.get_data(
            dataset=Dataset.TaiwanFuturesBlockTradingDailyReport,
            data_id=futures_id,
            start_date=date,
            timeout=timeout,
        )
        return futures_block_trading_daily_report

    def taiwan_option_block_trading_daily_report(
        self,
        option_id: str = "",
        date: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 選擇權鉅額交易買賣日報表（Backer、Sponsor 會員可用）
        Options block trading daily report (by futures dealer)

        資料區間 2026-12-24 ~ now，單次請求只提供一天資料。
        每列是「一家期貨商在一個契約、一個價位」的合計，不是逐筆成交；
        同價位有多家買方或賣方時，無法得知誰和誰成交。
        期貨商代號 999 結尾、名稱帶「自營」的是期貨商自營；
        其餘不能視為期貨商自己的部位。
        沒有鉅額交易的日子沒有資料。

        :param option_id (str): 選擇權代號("TXO")，不帶時回傳當日全部商品
        :param date (str): 日期("2026-12-24")
        :param timeout (int): timeout seconds, default None

        :return: 選擇權鉅額交易買賣日報表 TaiwanOptionBlockTradingDailyReport
        :rtype pd.DataFrame
        :rtype column date (str): 交易日期 Trading date
        :rtype column option_id (str): 選擇權代碼 Product code
        :rtype column contract_date (str): 契約月份("202701") Contract month
        :rtype column strike_price (float): 履約價 Strike price
        :rtype column call_put (str): 買賣權，call 買權、put 賣權 Call or put
        :rtype column price (float): 成交價 Trade price
        :rtype column dealer_code (str): 期貨商代號("F002000") Dealer code
        :rtype column dealer_name (str): 期貨商名稱 Dealer name
        :rtype column buy (int): 買進口數 Buy volume (contracts)
        :rtype column sell (int): 賣出口數 Sell volume (contracts)
        :rtype column trading_session (str): 交易時段，
            position 一般時段、after_market 盤後時段
            Trading session (position: regular, after_market: after-hours)
        """
        option_block_trading_daily_report = self.get_data(
            dataset=Dataset.TaiwanOptionBlockTradingDailyReport,
            data_id=option_id,
            start_date=date,
            timeout=timeout,
        )
        return option_block_trading_daily_report

    def taiwan_option_final_settlement_price(
        self,
        option_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        option_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 選擇權最後結算價
        :param option_id: 選擇權代號("TXO")
        :param start_date (str): 起始日期("2024-01-01")
        :param end_date (str): 結束日期("2024-12-31")
        :param timeout (int): timeout seconds, default None

        :return: 選擇權最後結算價 TaiwanOptionFinalSettlementPrice
        :rtype pd.DataFrame
        :rtype column date (str): 到期日
        :rtype column contract_month (str): 契約月份
        :rtype column option_type (str): 選擇權類型
        :rtype column option_id (str): 選擇權代碼
        :rtype column option_name (str): 選擇權名稱
        :rtype column settlement_price (float): 最後結算價
        :rtype column underlying_code (str): 標的證券代號
        :rtype column notional_value (float): 約定標的物價值
        """
        option_final_settlement_price = self.get_data(
            dataset=Dataset.TaiwanOptionFinalSettlementPrice,
            data_id=option_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=option_id_list,
        )
        return option_final_settlement_price

    def taiwan_stock_news(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 相關新聞
        :param stock_id: 股票代號("2330")
        :param start_date (str): 起始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 相關新聞 TaiwanStockNews
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column stock_id (str): 股票代碼
        :rtype column description (str): 描述
        :rtype column link (str): 連結
        :rtype column source (str): 來源
        :rtype column title (str): 標題
        """
        stock_news = self.get_data(
            dataset=Dataset.TaiwanStockNews,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
        )
        return stock_news

    def taiwan_stock_total_return_index(
        self,
        index_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 加權, 櫃買報酬指數
        :param index_id: index 代號,
            "TAIEX" (發行量加權股價報酬指數),
            "TPEx" (櫃買指數與報酬指數)
        :param start_date (str): 起始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 加權, 櫃買報酬指數 TaiwanStockTotalReturnIndex
        :rtype pd.DataFrame
        :rtype column price (float): 報酬指數
        :rtype column stock_id (str): 指數代碼
        :rtype column date (str): 日期
        """
        stock_total_return_index = self.get_data(
            dataset=Dataset.TaiwanStockTotalReturnIndex,
            data_id=index_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
        )
        stock_total_return_index.columns = stock_total_return_index.columns.map(
            dict(
                price="price",
                stock_id="index_id",
                date="date",
            )
        )
        return stock_total_return_index

    def taiwan_stock_capital_reduction_reference_price(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 減資恢復買賣參考價格
        :param stock_id (str): 股票代號("2330")
        :param start_date (str): 起始日期: "2018-03-31" or "2021-Q1"
        :param end_date (str): 結束日期 "2021-06-30" or "2021-Q2"
        :param timeout (int): timeout seconds, default None

        :return: 減資恢復買賣參考價格 TaiwanStockCapitalReductionReferencePrice
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column stock_id (str): 股票代碼
        :rtype column ClosingPriceonTheLastTradingDay (float): 停止買賣前收盤價格
        :rtype column PostReductionReferencePrice (float): 恢復買賣參考價
        :rtype column LimitUp (float): 漲停價格
        :rtype column LimitDown (float): 跌停價格
        :rtype column OpeningReferencePrice (float): 開盤競價基準
        :rtype column ExrightReferencePrice (float): 除權參考價
        :rtype column ReasonforCapitalReduction (str): 減資原因
        """
        taiwan_stock_capital_reduction_reference_price = self.get_data(
            dataset=Dataset.TaiwanStockCapitalReductionReferencePrice,
            data_id=stock_id,
            start_date=str(pd.Period(start_date).asfreq("D", "end")),
            end_date=(
                str(pd.Period(end_date).asfreq("D", "end")) if end_date else ""
            ),
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return taiwan_stock_capital_reduction_reference_price

    def taiwan_stock_market_value(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 台灣個股市值
        :param timeout (int): timeout seconds, default None

        :return: 台灣個股市值 TaiwanStockMarketValue
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column stock_id (str): 股票代碼
        :rtype column market_value (float): 市值
        """
        tw_stock_market_value = self.get_data(
            dataset=Dataset.TaiwanStockMarketValue,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return tw_stock_market_value

    def taiwan_stock_price_limit(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 每日漲跌停價
        :param timeout (int): timeout seconds, default None

        :return: 每日漲跌停價 TaiwanStockPriceLimit
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column stock_id (str): 股票代碼
        :rtype column reference_price (float): 參考價
        :rtype column limit_up (float): (Sponsor Pro) 漲停價
        :rtype column limit_down (float): (Sponsor Pro) 跌停價
        """
        tw_stock_price_limit = self.get_data(
            dataset=Dataset.TaiwanStockPriceLimit,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return tw_stock_price_limit

    def taiwan_stock_10year(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 台灣個股10年平均收盤價
        :param timeout (int): timeout seconds, default None

        :return: 台灣個股10年平均收盤價 TaiwanStock10Year
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column stock_id (str): 股票代碼
        :rtype column close (float): 股價
        """
        tw_stock_10year = self.get_data(
            dataset=Dataset.TaiwanStock10Year,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return tw_stock_10year

    def taiwan_stock_weekly(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 台股週 K 資料表
        :param timeout (int): timeout seconds, default None

        :return: 台股週 K 資料表 TaiwanStockWeekPrice
        :rtype pd.DataFrame
        :rtype column stock_id (str): 股票代碼
        :rtype column yweek (str): 週日期
        :rtype column max (float): 最高價
        :rtype column min (float): 最低價
        :rtype column trading_volume (int)): 成交量
        :rtype column trading_money (int): 成交金額
        :rtype column trading_turnover (int): 交易筆數
        :rtype column date (str): 日期
        :rtype column close (float): 收盤價
        :rtype column open (float): 開盤價
        :rtype column spread (float): 漲跌幅
        """
        tw_stock_weekly = self.get_data(
            dataset=Dataset.TaiwanStockWeekPrice,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return tw_stock_weekly

    def taiwan_stock_monthly(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 台股月 K 資料表
        :param timeout (int): timeout seconds, default None

        :return: 台股月 K 資料表 TaiwanStockMonthPrice
        :rtype pd.DataFrame
        :rtype column stock_id (str): 股票代碼
        :rtype column ymonth (str): 月日期
        :rtype column max (float): 最高價
        :rtype column min (float): 最低價
        :rtype column trading_volume (int)): 成交量
        :rtype column trading_money (int): 成交金額
        :rtype column trading_turnover (int): 交易筆數
        :rtype column date (str): 日期
        :rtype column close (float): 收盤價
        :rtype column open (float): 開盤價
        :rtype column spread (float): 漲跌幅
        """
        tw_stock_monthly = self.get_data(
            dataset=Dataset.TaiwanStockMonthPrice,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return tw_stock_monthly

    def taiwan_stock_kbar(
        self,
        stock_id: str = "",
        stock_id_list: typing.List[str] = None,
        date: str = "",
        timeout: int = None,
        use_async: bool = False,
        use_object: bool = False,
        period: typing.Union[int, str] = "1min",
    ) -> pd.DataFrame:
        """get 台股分 K 資料表
        :param stock_id (str): 股票代碼, 加權指數請帶 "TAIEX"
        :param timeout (int): timeout seconds, default None
        :param use_object (bool): 是否透過 signed URL 下載整日 parquet 資料物件,
            設為 True 時忽略 stock_id, stock_id_list, use_async 參數, default False
        :param period (int | str): K 線週期, default "1min" (原始 1 分 K)。
            可帶 "5min", "10min", "15min", "30min", "60min", "1h"
            或分鐘數 (e.g. 15)。5 / 10 / 15 / 30 / 60 分由 API 直接回傳合成
            結果; 其他分鐘數 (e.g. 45) 與 use_object=True 時於本機由 1 分 K
            重取樣, 兩者規則相同。minute 為 K 棒起始時間, 每天從 09:00
            對齊、不跨日, 13:30 收盤那筆併入最後一根 (e.g. 60 分 K 為
            09:00 ~ 13:00 五根), 14:30 盤後定價維持獨立一根; 興櫃午後
            連續議價延伸到 15:00, 規則詳見 FinMind.utility.kbar.resample_kbar

        :return: 台股分 K 資料表 TaiwanStockKBar
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column minute (str): 分
        :rtype column stock_id (str): 股票代碼
        :rtype column open (float): 開盤價
        :rtype column high (float): 最高價
        :rtype column low (float): 最低價
        :rtype column close (float): 收盤價
        :rtype column volume (int): 成交量
        """
        minutes = parse_kbar_period(period)
        if use_object:
            taiwan_stock_bar = self.get_object(
                dataset=Dataset.TaiwanStockKBar,
                date=date,
                timeout=timeout,
            )
            return resample_kbar(taiwan_stock_bar, minutes)
        self._require_data_id(
            Dataset.TaiwanStockKBar, "stock_id", stock_id, stock_id_list
        )
        api_period = kbar_api_period(minutes)
        taiwan_stock_bar = self.get_data(
            dataset=Dataset.TaiwanStockKBar,
            data_id=stock_id,
            data_id_list=stock_id_list,
            start_date=date,
            timeout=timeout,
            use_async=use_async,
            extra_params=_kbar_extra_params(api_period),
        )
        if api_period:
            return taiwan_stock_bar
        return resample_kbar(taiwan_stock_bar, minutes)

    def taiwan_stock_delisting(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 台股個股下市下櫃表
        :param timeout (int): timeout seconds, default None

        :return: 台股個股下市下櫃表 TaiwanStockDelisting
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column stock_id (str): 股票代碼
        :rtype column stock_name (str): 股票名稱
        :rtype column market (str): 市場別("twse", "tpex")
        :rtype column reason (str): 下市原因
        :rtype column transfer_date (str): 轉市場日
        :rtype column date_source (str): 下市日來源("official", "estimated")
        """
        taiwan_stock_delisting = self.get_data(
            dataset=Dataset.TaiwanStockDelisting,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return taiwan_stock_delisting

    def taiwan_total_exchange_margin_maintenance(
        self,
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 台灣大盤融資維持率
        :param start_date (str): 開始日期("2023-01-01")
        :param end_date (str): 結束日期("2023-01-31")
        :param timeout (int): timeout seconds, default None

        :return: 台灣大盤融資維持率 TaiwanTotalExchangeMarginMaintenance
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column TotalExchangeMarginMaintenance (float): 大盤融資維持率
        """
        tw_total_exchange_mMargin_maintenance = self.get_data(
            dataset=Dataset.TaiwanTotalExchangeMarginMaintenance,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
        )
        return tw_total_exchange_mMargin_maintenance

    def taiwan_stock_margin_maintenance(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 個股融資維持率（Sponsor）

        個股融資維持率為估算指標：僅個股融資餘額張數為公開資訊，個股融資
        金額並未公開，因此本資料集無官方真值可對照，與其他服務的估算結果
        不會完全一致。融資成數以法定上限計（上市六成；上櫃 2014-11-10 起
        六成、之前五成），警示股／處置股實際成數可能較低。融資成本線為
        名目值，已調整股數事件（分割／面額變更／減資／配股）並扣除現金
        股利。上市自 2001-01-05 起、上櫃自 2007-01-04 起。

        :param stock_id (str): 股票代號("2330")
        :param start_date (str): 起始日期("2024-01-02")
        :param end_date (str): 結束日期("2024-01-31")
        :param timeout (int): timeout seconds, default None

        :return: 個股融資維持率 TaiwanStockMarginMaintenance
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column stock_id (str): 股票代號
        :rtype column margin_balance (int): 融資餘額（張）
        :rtype column margin_cost (float): 融資成本線，
            估算的融資部位移動加權平均成本
        :rtype column margin_ratio (float): 融資成數，實際採用值(0.6 / 0.5)
        :rtype column margin_maintenance (float): 融資維持率(%)，例 156.1
        """
        stock_margin_maintenance = self.get_data(
            dataset=Dataset.TaiwanStockMarginMaintenance,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return stock_margin_maintenance

    def us_stock_info(self, timeout: int = None) -> pd.DataFrame:
        """get 美國股票代碼總覽
        :param timeout (int): timeout seconds, default None

        :return: 美國股票代碼總覽 USStockInfo
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column stock_id (str): 股票代碼
        :rtype column Country (str): 國家
        :rtype column IPOYear (str): IPOYear
        :rtype column MarketCap (str): 市值
        :rtype column Subsector (str): 類別
        :rtype column stock_name (str): 股票名稱
        """
        stock_info = self.get_data(
            dataset=Dataset.USStockInfo,
            timeout=timeout,
        )
        return stock_info

    def us_stock_price(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 美國股價資料表
        :param stock_id (str): 股票代號("VOO")
        :param start_date (str): 開始日期("2023-01-01")
        :param end_date (str): 結束日期("2023-01-31")
        :param timeout (int): timeout seconds, default None

        :return: 美國股價資料表 USStockPrice
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column stock_id (str): 股票代碼
        :rtype column Adj_Close (float): 調整股價
        :rtype column Close (float): 收盤價
        :rtype column High (float): 最高價
        :rtype column Low (float): 最低價
        :rtype column Open (float): 開盤價
        :rtype column Volume (int): 成交量
        """
        stock_price = self.get_data(
            dataset=Dataset.USStockPrice,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
        )
        return stock_price

    def taiwan_stock_tick_snapshot(
        self,
        stock_id: typing.Union[str, typing.List[str]] = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 台股即時資訊 taiwan_stock_tick_snapshot (只限 sponsor 會員使用)
        Sponsor 會員約 10 秒更新一次；Sponsor Pro 會員約每秒更新一次，
        並另外回傳 yesterday_close 起的 11 個欄位、上市櫃盤前試撮，
        以及上市櫃盤中零股 (odd_lot_ 開頭的 13 個欄位)。
        依臺灣證券交易所規定，使用台股即時資料須於 2027-01-31 前在會員中心
        填寫姓名、電話、地址，逾期未填寫將無法使用
        (https://finmindtrade.com/analysis/#/account/user)。
        未填寫時會提醒一次；逾期未填寫會 raise RealtimeProfileRequiredError。
        :param stock_id (Union(str, List[str])): 股票代號("2330")，也支援 3 碼指數代號
            (例 "001"=加權指數, "101"=櫃買加權)；完整指數對照表：
            https://finmind.github.io/tutor/TaiwanMarket/IndexCodes/
            也支援 6 碼權證代號 (例 "030001"、"05170T")，欄位與個股相同；
            權證代號請以字串傳入，保留開頭的 0。
            可傳 list 一次取多檔，個股、指數與權證可混在同一個 list，
            回傳順序同請求 (例 ["2330", "030001", "05170T"])；
            目前留空則回傳全部股票 (只含個股，不含權證；權證須帶 data_id 查詢)。
            依臺灣證券交易所規範，自 2027-02-01 起，
            台股即時報價 snapshot 每次請求最多 50 檔，
            且不再支援不帶 data_id 一次取得全部股票，
            請改為分批帶入 data_id（每次最多 50 檔）。
            In accordance with Taiwan Stock Exchange (TWSE) regulations,
            starting 2027-02-01, the Taiwan stock real-time snapshot accepts
            at most 50 stocks per request, and fetching all stocks at once
            without data_id will no longer be supported. Please pass data_id
            in batches of up to 50.
        :param timeout (int): timeout seconds, default None

        :return: 台股即時資訊 taiwan_stock_tick_snapshot
        :rtype pd.DataFrame
        :rtype column open (float): 開盤價
        :rtype column high (float): 最高價
        :rtype column low (float): 最低價
        :rtype column close (float): 最新成交價
        :rtype column change_price (float): 漲跌
        :rtype column change_rate (float): 漲跌百分比
        :rtype column average_price (float): 平均成交價
        :rtype column volume (int): 成交量
        :rtype column total_volume (int): 累積成交量
        :rtype column amount (int): 交易金額
        :rtype column total_amount (int): 累積交易金額
        :rtype column yesterday_volume (int): 昨日成交量
        :rtype column buy_price (float): 買入價
        :rtype column buy_volume (int): 買入量
        :rtype column sell_price (float): 賣出價
        :rtype column sell_volume (int): 賣出量
        :rtype column volume_ratio (float): 昨日與今日成交量比
        :rtype column date (str): 成交時間
        :rtype column stock_id (str): 股票代碼
        :rtype column TickType (int): 成交種類
        :rtype column yesterday_close (float): (Sponsor Pro) 昨收價
        :rtype column limit_up (float): 漲停價，無漲跌停限制時為 None
        :rtype column limit_down (float): 跌停價，無漲跌停限制時為 None
        :rtype column buy_prices (List[float]): (Sponsor Pro) 委買一～五檔價格
        :rtype column buy_volumes (List[int]): (Sponsor Pro) 委買一～五檔數量
        :rtype column sell_prices (List[float]): (Sponsor Pro) 委賣一～五檔價格
        :rtype column sell_volumes (List[int]): (Sponsor Pro) 委賣一～五檔數量
        :rtype column inside_volume (int): (Sponsor Pro) 內盤成交量
        :rtype column outside_volume (int): (Sponsor Pro) 外盤成交量
        :rtype column after_hours_volume (int): (Sponsor Pro) 盤後定價成交量
        :rtype column is_closed (bool): (Sponsor Pro) 是否已收盤
        :rtype column odd_lot_date (str): (Sponsor Pro) 零股最近成交時間 (13:40 後為盤後零股)
        :rtype column odd_lot_open (float): (Sponsor Pro) 零股開盤價
        :rtype column odd_lot_high (float): (Sponsor Pro) 零股最高價
        :rtype column odd_lot_low (float): (Sponsor Pro) 零股最低價
        :rtype column odd_lot_close (float): (Sponsor Pro) 零股最新成交價 (13:40 後為盤後零股)
        :rtype column odd_lot_change_price (float): (Sponsor Pro) 零股漲跌
        :rtype column odd_lot_change_rate (float): (Sponsor Pro) 零股漲跌百分比
        :rtype column odd_lot_total_volume (int): (Sponsor Pro) 零股累積成交量 (股，13:40 後為盤中＋盤後合計)
        :rtype column odd_lot_buy_price (float): (Sponsor Pro) 零股最佳一檔委買價 (13:40 後為盤後零股)
        :rtype column odd_lot_buy_volume (int): (Sponsor Pro) 零股最佳一檔委買量 (股)
        :rtype column odd_lot_sell_price (float): (Sponsor Pro) 零股最佳一檔委賣價 (13:40 後為盤後零股)
        :rtype column odd_lot_sell_volume (int): (Sponsor Pro) 零股最佳一檔委賣量 (股)
        :rtype column odd_lot_is_simulated (bool): (Sponsor Pro) 是否為零股試撮
        標註 (Sponsor Pro) 的欄位僅 Sponsor Pro 會員回傳，Sponsor 會員的
        DataFrame 不含這些欄位；指數代號也不含這些欄位。
        權證 (Sponsor Pro)：欄位與個股相同；更新頻率依成交活躍度分級，
        最近 300 秒內有成交約每秒更新、近 5 個交易日有成交約 5 秒更新、
        其餘約 10 秒更新。Sponsor 會員查權證同個股約 10 秒更新。
        上市櫃盤前試撮 (Sponsor Pro)：08:30~09:00 尚未成交的股票，close 為試撮價、
        volume / total_volume 為試撮累計量、date 為試撮時間、TickType 為 0；
        09:00 開盤後以實際成交為準。興櫃股票沒有盤前試撮。
        上市櫃盤中零股 (Sponsor Pro)：09:00~13:30，odd_lot_ 開頭欄位為盤中零股
        行情，成交量與委買賣量單位為股；興櫃股票的 odd_lot_ 欄位為 None。
        13:40 後含盤後零股：odd_lot_close、odd_lot_date、最佳一檔委買委賣價
        為盤後零股，odd_lot_total_volume 為盤中＋盤後合計；
        odd_lot_open / high / low 仍為盤中零股。
        """
        taiwan_stock_tick_snapshot = self.get_taiwan_stock_tick_snapshot(
            dataset=Dataset.TaiwanStockTickSnapshot,
            data_id=stock_id,
            timeout=timeout,
        )
        return taiwan_stock_tick_snapshot

    def taiwan_futures_snapshot(
        self,
        futures_id: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 台股期貨即時資訊 taiwan_futures_snapshot (只限 sponsor 會員使用)
        (目前支援台指期、約 10 秒更新一次)
        :param futures_id (str): 股票代號("TXF")
        :param timeout (int): timeout seconds, default None

        :return: 台股期貨即時資訊 taiwan_futures_snapshot
        :rtype pd.DataFrame
        :rtype column open (float): 開盤價
        :rtype column high (float): 最高價
        :rtype column low (float): 最低價
        :rtype column close (float): 最新成交價
        :rtype column change_price (float): 漲跌
        :rtype column change_rate (float): 漲跌百分比
        :rtype column average_price (float): 平均成交價
        :rtype column volume (int): 成交量
        :rtype column total_volume (int): 累積成交量
        :rtype column amount (int): 交易金額
        :rtype column total_amount (int): 累積交易金額
        :rtype column yesterday_volume (int): 昨日成交量
        :rtype column buy_price (float): 買入價
        :rtype column buy_volume (int): 買入量
        :rtype column sell_price (float): 賣出價
        :rtype column sell_volume (int): 賣出量
        :rtype column volume_ratio (float): 昨日與今日成交量比
        :rtype column date (str): 成交時間
        :rtype column futures_id (str): 期貨代碼
        :rtype column TickType (int): 成交種類
        """
        futures_snapshot = self.get_taiwan_futures_snapshot(
            dataset=Dataset.TaiwanFuturesSnapshot,
            data_id=futures_id,
            timeout=timeout,
        )
        return futures_snapshot

    def taiwan_options_snapshot(
        self,
        options_id: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 台股選擇權即時資訊 taiwan_options_snapshot (只限 sponsor 會員使用)
        (目前支援台指選擇權、約 10 秒更新一次)
        :param options_id (str): 股票代號("TXO")
        :param timeout (int): timeout seconds, default None

        :return: 台股選擇權即時資訊 taiwan_options_snapshot
        :rtype pd.DataFrame
        :rtype column open (float): 開盤價
        :rtype column high (float): 最高價
        :rtype column low (float): 最低價
        :rtype column close (float): 最新成交價
        :rtype column change_price (float): 漲跌
        :rtype column change_rate (float): 漲跌百分比
        :rtype column average_price (float): 平均成交價
        :rtype column volume (int): 成交量
        :rtype column total_volume (int): 累積成交量
        :rtype column amount (int): 交易金額
        :rtype column total_amount (int): 累積交易金額
        :rtype column yesterday_volume (int): 昨日成交量
        :rtype column buy_price (float): 買入價
        :rtype column buy_volume (int): 買入量
        :rtype column sell_price (float): 賣出價
        :rtype column sell_volume (int): 賣出量
        :rtype column volume_ratio (float): 昨日與今日成交量比
        :rtype column date (str): 成交時間
        :rtype column options_id (str): 選擇權代碼
        :rtype column TickType (int): 成交種類
        """
        options_snapshot = self.get_taiwan_options_snapshot(
            dataset=Dataset.TaiwanOptionsSnapshot,
            data_id=options_id,
            timeout=timeout,
        )
        return options_snapshot

    def taiwan_stock_convertible_bond_info(
        self, timeout: int = None
    ) -> pd.DataFrame:
        """get 可轉債總覽
        :param timeout (int): timeout seconds, default None

        :return: 可轉債總覽 TaiwanStockConvertibleBondInfo
        :rtype pd.DataFrame
        :rtype column cb_id (str): 可轉債代碼
        :rtype column cb_name (str): 可轉債名稱
        :rtype column InitialDateOfConversion (str): 轉換起日
        :rtype column DueDateOfConversion (str): 轉換迄日
        :rtype column IssuanceAmount (int): 原始發行總額
        """
        df = self.get_data(
            dataset=Dataset.TaiwanStockConvertibleBondInfo,
            timeout=timeout,
        )
        return df

    def taiwan_stock_convertible_bond_daily(
        self,
        cb_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 可轉債日成交資訊
        :param cb_id (str): 可轉債代號("2330")
        :param start_date (str): 開始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 可轉債日成交資訊 TaiwanStockConvertibleBondDaily
        :rtype pd.DataFrame
        :rtype column cb_id: (str): 可轉債代碼
        :rtype column cb_name: (str): 可轉債名稱
        :rtype column transaction_type: (str): 交易狀態
        :rtype column close: (float): 收盤價
        :rtype column change: (float): 漲跌幅
        :rtype column open: (float): 開盤價
        :rtype column max: (float): 最高價
        :rtype column min: (float): 最低價
        :rtype column no_of_transactions: (int): 交易筆數
        :rtype column unit: (int): 成交量
        :rtype column trading_value: (int): 成交金額
        :rtype column avg_price: (float): 成交均價
        :rtype column next_ref_price: (float): 明日參考價
        :rtype column next_max_limit: (float): 明日漲停價
        :rtype column next_min_limit: (float): 明日跌停價
        :rtype column date: (str): 日期
        """
        df = self.get_data(
            dataset=Dataset.TaiwanStockConvertibleBondDaily,
            data_id=cb_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
        )
        return df

    def taiwan_stock_convertible_bond_institutional_investors(
        self,
        cb_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 可轉債三大法人日交易資訊
        :param cb_id (str): 可轉債代號("2330")
        :param start_date (str): 開始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 可轉債三大法人日交易資訊 TaiwanStockConvertibleBondInstitutionalInvestors
        :rtype pd.DataFrame
        :rtype column Foreign_Investor_Buy: (int): 外資買入數量
        :rtype column Foreign_Investor_Sell: (int): 外資賣出數量
        :rtype column Foreign_Investor_Overbuy: (int): 外資買超數量
        :rtype column Investment_Trust_Buy: (int): 投信買入數量
        :rtype column Investment_Trust_Sell: (int): 投信賣出數量
        :rtype column Investment_Trust_Overbuy: (int): 投信買超數量
        :rtype column Dealer_self_Buy: (int): 自營商買入數量
        :rtype column Dealer_self_Sell: (int): 自營商賣出數量
        :rtype column Dealer_self_Overbuy: (int): 自營商買超數量
        :rtype column Total_Overbuy: (int): 總買超數量
        :rtype column cb_id: (str): 可轉債代碼
        :rtype column cb_name: (str): 可轉債名稱
        :rtype column date: (str): 日期
        """
        df = self.get_data(
            dataset=Dataset.TaiwanStockConvertibleBondInstitutionalInvestors,
            data_id=cb_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
        )
        return df

    def taiwan_stock_convertible_bond_daily_overview(
        self,
        cb_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 可轉債每日總覽資訊
        :param cb_id (str): 可轉債代號("2330")
        :param start_date (str): 開始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 可轉債每日總覽資訊 TaiwanStockConvertibleBondDailyOverview
        :rtype pd.DataFrame
        :rtype column cb_id: (str): 可轉債代碼
        :rtype column cb_name: (str): 可轉債名稱
        :rtype column date: (str): 日期
        :rtype column InitialDateOfConversion: (str): 轉換起日
        :rtype column DueDateOfConversion: (str): 轉換迄日
        :rtype column InitialDateOfStopConversion: (str): 最近停止轉換起日
        :rtype column DueDateOfStopConversion: (str): 最近停止轉換迄日
        :rtype column ConversionPrice: (float): 轉換價格
        :rtype column NextEffectiveDateOfConversionPrice: (str): 下次轉換價格生效日期
        :rtype column LatestInitialDateOfPut: (str): 最近賣回權起日
        :rtype column LatestDueDateOfPut: (str): 最近賣回權迄日
        :rtype column LatestPutPrice: (float): 最近賣回權價格
        :rtype column InitialDateOfEarlyRedemption: (str): 強制贖回起日
        :rtype column DueDateOfEarlyRedemption: (str): 強制贖回迄日
        :rtype column EarlyRedemptionPrice: (float): 強制贖回價格
        :rtype column DateOfDelisted: (str): 終止櫃檯買賣日
        :rtype column IssuanceAmount: (float): 原始發行總額
        :rtype column OutstandingAmount: (float): 上月底發行餘額
        :rtype column ReferencePrice: (float): 轉債參考價格
        :rtype column PriceOfUnderlyingStock: (float): 轉換標的股票價格
        :rtype column InitialDateOfSuspension: (str): 停止交易起日
        :rtype column DueDateOfSuspension: (str): 停止交易迄日
        :rtype column CouponRate: (float): 票面利率
        """
        df = self.get_data(
            dataset=Dataset.TaiwanStockConvertibleBondDailyOverview,
            data_id=cb_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
        )
        return df

    def taiwan_stock_margin_short_sale_suspension(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 暫停融券賣出表(融券回補日)
        :param stock_id (str): 股票代號("2330")
        :param start_date (str): 開始日期("2018-01-01")
        :param end_date (str): 結束日期("2021-03-06")
        :param timeout (int): timeout seconds, default None

        :return: 暫停融券賣出表(融券回補日) TaiwanStockMarginShortSaleSuspension
        :rtype pd.DataFrame
        :rtype column stock_id: (str): 股票代碼
        :rtype column date: (str): 開始日期
        :rtype column end_date: (str): 結束日期
        :rtype column reason: (str): 停券原因
        """
        df = self.get_data(
            dataset=Dataset.TaiwanStockMarginShortSaleSuspension,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return df

    def taiwan_stock_trading_daily_report(
        self,
        stock_id: str = "",
        securities_trader_id: str = "",
        stock_id_list: typing.List[str] = None,
        securities_trader_id_list: typing.List[str] = None,
        date: str = "",
        timeout: int = None,
        use_async: bool = False,
        use_object: bool = False,
    ) -> pd.DataFrame:
        """get 當日券商分點表
        :param stock_id (str): 股票代號("2330")
        :param securities_trader_id (str): 券商代號("1020")
        :param date (str): 日期("2018-01-01")
        :param timeout (int): timeout seconds, default None
        :param use_async (bool): 是否使用非同步下載, default False
        :param use_object (bool): 是否透過 signed URL 下載整日 parquet 資料物件,
            設為 True 時忽略 stock_id, securities_trader_id, stock_id_list,
            securities_trader_id_list, use_async 參數, default False

        :return: 當日券商分點表 TaiwanStockTradingDailyReport
        :rtype pd.DataFrame
        :rtype column securities_trader (str): 券商名稱
        :rtype column price (float): 成交價
        :rtype column buy (int): 買進股數
        :rtype column sell (int): 賣出股數
        :rtype column securities_trader_id (str): 券商代碼
        :rtype column stock_id (str): 股票代碼
        :rtype column date (str): 日期
        """
        if use_object:
            return self.get_object(
                dataset=Dataset.TaiwanStockTradingDailyReport,
                date=date,
                timeout=timeout,
            )
        # 只有完全沒有篩選條件時才展開全市場股票清單；
        # 有指定券商分點時直接依券商查詢，不逐檔下載全市場
        if not (
            stock_id
            or stock_id_list
            or securities_trader_id
            or securities_trader_id_list
        ):
            stock_id_list = self._get_stock_id_list(date, timeout)

        stock_trading_daily_report = self.get_data(
            dataset=Dataset.TaiwanStockTradingDailyReport,
            data_id=stock_id,
            securities_trader_id=securities_trader_id,
            data_id_list=stock_id_list,
            securities_trader_id_list=securities_trader_id_list,
            start_date=date,
            end_date=date,
            timeout=timeout,
            use_async=use_async,
        )
        return stock_trading_daily_report

    def taiwan_stock_warrant_trading_daily_report(
        self,
        stock_id: str = "",
        securities_trader_id: str = "",
        stock_id_list: typing.List[str] = None,
        # securities_trader_id_list: typing.List[str] = None,
        date: str = "",
        timeout: int = None,
        use_async: bool = False,
        use_object: bool = False,
    ) -> pd.DataFrame:
        """get 當日權證券商分點表
        :param stock_id (str): 股票代號("2330")
        :param securities_trader_id (str): 券商代號("1020")
        :param date (str): 日期("2018-01-01")
        :param timeout (int): timeout seconds, default None
        :param use_async (bool): 是否使用非同步下載, default False
        :param use_object (bool): 是否透過 signed URL 下載整日 parquet 資料物件,
            設為 True 時忽略 stock_id, securities_trader_id, stock_id_list,
            use_async 參數, default False

        :return: 當日權證券商分點表 TaiwanStockWarrantTradingDailyReport
        :rtype pd.DataFrame
        :rtype column securities_trader (str): 券商名稱
        :rtype column price (float): 成交價
        :rtype column buy (int): 買進股數
        :rtype column sell (int): 賣出股數
        :rtype column securities_trader_id (str): 券商代碼
        :rtype column stock_id (str): 股票代碼
        :rtype column date (str): 日期
        """
        if use_object:
            return self.get_object(
                dataset=Dataset.TaiwanStockWarrantTradingDailyReport,
                date=date,
                timeout=timeout,
            )
        stock_trading_daily_report = self.get_data(
            dataset=Dataset.TaiwanStockWarrantTradingDailyReport,
            data_id=stock_id,
            securities_trader_id=securities_trader_id,
            data_id_list=stock_id_list,
            # securities_trader_id_list=securities_trader_id_list,
            start_date=date,
            end_date=date,
            timeout=timeout,
            use_async=use_async,
        )
        return stock_trading_daily_report

    def taiwan_stock_trading_daily_report_secid_agg(
        self,
        stock_id: str = "",
        securities_trader_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_object: bool = False,
    ) -> pd.DataFrame:
        """get 當日券商分點統計表
        :param stock_id (str): 股票代號("2330")
        :param securities_trader_id (str): 券商代號("1020")
        :param start_date (str): 日期("2018-01-01")
        :param end_date (str): 日期("2018-01-02")
        :param timeout (int): timeout seconds, default None
        :param use_object (bool): 是否透過 signed URL 下載整日 parquet 資料物件,
            設為 True 時下載 start_date 當日所有股票、所有券商分點資料,
            忽略 stock_id, securities_trader_id, end_date 參數 (限 sponsorpro),
            default False

        :return: 當日券商分點統計表 TaiwanStockTradingDailyReportSecIdAgg
        :rtype pd.DataFrame
        :rtype column securities_trader (str): 券商名稱
        :rtype column securities_trader_id (str): 券商代碼
        :rtype column stock_id (str): 股票代碼
        :rtype column date (str): 日期
        :rtype column buy_volume (int): 買進總股數
        :rtype column sell_volume (int): 賣出總股數
        :rtype column buy_price (float): 買進均價
        :rtype column sell_price (float): 賣出均價
        """
        if use_object:
            return self.get_object(
                dataset=Dataset.TaiwanStockTradingDailyReportSecIdAgg,
                date=start_date,
                timeout=timeout,
            )
        stock_trading_daily_report_secid_agg = self.get_data(
            dataset=Dataset.TaiwanStockTradingDailyReportSecIdAgg,
            data_id=stock_id,
            securities_trader_id=securities_trader_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
        )
        return stock_trading_daily_report_secid_agg

    def taiwan_business_indicator(
        self,
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 台灣每月景氣對策信號表
        :param start_date (str): 日期("2018-01-01")
        :param end_date (str): 日期("2018-01-02")
        :param timeout (int): timeout seconds, default None

        :return: 台灣每月景氣對策信號表 TaiwanBusinessIndicator
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column leading (float): 領先指標綜合指數
        :rtype column leading_notrend (float): 領先指標不含趨勢指數
        :rtype column coincident (float): 同時指標綜合指數
        :rtype column coincident_notrend (float): 同時指標不含趨勢指數
        :rtype column lagging (float): 落後指標綜合指數
        :rtype column lagging_notrend (float): 落後指標不含趨勢指數
        :rtype column monitoring (float): 景氣對策信號綜合分數
        :rtype column monitoring_color (str): 景氣對策信號
        """
        taiwan_business_indicator = self.get_data(
            dataset=Dataset.TaiwanBusinessIndicator,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
        )
        return taiwan_business_indicator

    def taiwan_interest_rate(
        self,
        rate_type: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 台灣利率（銀行定期存款、貨幣市場利率）
        Taiwan Interest Rate (bank time deposit & money market rates)

        資料來源：中央銀行。月資料，date 為資料月份最後一天，
        次月才公布，回測時請使用前一個月的值。
        資料區間 1987-05-31 ~ now（定期存款 2001-01-31 起）。

        rate_type 利率種類與天期 tenor：
        TimeDeposit 定期存款：1M, 3M, 6M, 9M, 1Y, 2Y, 3Y
        InterbankCall 金融業拆款：ALL
        CommercialPaperPrimary 商業本票（初級）：1-30D, 31-90D, 91-180D
        CommercialPaperSecondary 商業本票（次級）：1-30D, 31-90D, 91-180D
        NegotiableCDSecondary 可轉讓定期存單（次級）：1-90D, 91-180D
        BankersAcceptanceSecondary 銀行承兌匯票（次級，最後一筆 2020-05）：
        1-30D, 31-90D, 91-180D
        TreasuryBillPrimary 國庫券（初級）：1-91D, 92-182D, 183-364D
        TreasuryBillSecondary 國庫券（次級）：1-30D, 31-91D, 92-182D
        BondRepoSecondary 公債附條件交易（次級）：1-30D, 31-90D, 91-180D

        定期存款為月底牌告利率，金融業拆款為月平均。
        定期存款的五大銀行名單於 2008-11 更換（彰化銀行改為土地銀行）。
        沒有報價的月份沒有該列（不補 0）；
        國庫券不是每月都有，不適合當連續序列。
        第一銀行一年期固定利率定存常用於台股三因子模型，
        商業本票（次級）1-30D 常用於選擇權評價。

        :param rate_type (str): 利率種類("TimeDeposit")，不帶時回傳全部種類
        :param start_date (str): 起始日期("2026-01-01")
        :param end_date (str): 結束日期("2026-11-30")
        :param timeout (int): timeout seconds, default None

        :return: 台灣利率 TaiwanInterestRate
        :rtype pd.DataFrame
        :rtype column date (str): 日期（資料月份最後一天）
        :rtype column rate_type (str): 利率種類
        :rtype column institution (str): 機構（銀行名稱；市場利率為「市場」）
        :rtype column tenor (str): 天期
        :rtype column rate_method (str): 計息方式
            （定期存款 fixed 固定／floating 機動；市場利率為空字串）
        :rtype column annual_rate (float): 年利率（%）
        """
        taiwan_interest_rate = self.get_data(
            dataset=Dataset.TaiwanInterestRate,
            data_id=rate_type,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
        )
        return taiwan_interest_rate

    def taiwan_stock_disposition_securities_period(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 公布處置有價證券表
        :param stock_id (str): 股票代號("2330")
        :param start_date (str): 日期("2018-01-01")
        :param end_date (str): 日期("2018-01-02")
        :param timeout (int): timeout seconds, default None

        :return: 公布處置有價證券表 TaiwanStockDispositionSecuritiesPeriod
        :rtype pd.DataFrame
        :rtype column date (str): 公布日期
        :rtype column stock_id (str): 股票代碼
        :rtype column stock_name (str): 股票名稱
        :rtype column disposition_cnt (int): 累計次數
        :rtype column condition (str): 處置條件
        :rtype column measure (str): 處置內容
        :rtype column period_start (str): 處置開始日期
        :rtype column period_end (str): 處置結束日期
        """
        stock_disposition_securities_period = self.get_data(
            dataset=Dataset.TaiwanStockDispositionSecuritiesPeriod,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return stock_disposition_securities_period

    def taiwan_stock_industry_chain(
        self,
        stock_id: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 個體公司所屬產業鏈
        :param stock_id (str): 股票代號("2330")
        :param timeout (int): timeout seconds, default None

        :return: 個體公司所屬產業鏈 TaiwanStockIndustryChain
        :rtype pd.DataFrame
        :rtype column stock_id (str): 股票代碼
        :rtype column industry (str): 所屬產業
        :rtype column sub_industry (str): 子類別
        """
        stock_industry_chain = self.get_data(
            dataset=Dataset.TaiwanStockIndustryChain,
            stock_id=stock_id,
            timeout=timeout,
        )
        return stock_industry_chain

    def taiwan_stock_industry_chain_money_flow(
        self,
        date: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 台股產業鏈資金流向（Sponsor）

        計算每日交易資金在各產業鏈的分佈：以個體公司所屬產業鏈
        （industry／sub_industry）彙總每日個股成交。sub_industry 為空字串的
        列為該產業鏈總計（成分股不重複計算，不等於子產業列加總）；一檔股票
        可屬多條產業鏈，各產業鏈佔比加總會超過 100%。

        :param date (str): 資料日期("2026-07-17")；資料量大，一次提供一天
        :param timeout (int): timeout seconds, default None

        :return: 台股產業鏈資金流向 TaiwanStockIndustryChainMoneyFlow
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column industry (str): 產業鏈
        :rtype column sub_industry (str): 子產業；空字串代表該產業鏈總計列
        :rtype column stock_count (int): 成分股數（當日有成交）
        :rtype column trading_volume (int): 成交股數合計
        :rtype column trading_money (int): 成交金額合計
        :rtype column trading_money_pct (float): 佔當日全市場個股成交金額比重(%)
        """
        industry_chain_money_flow = self.get_data(
            dataset=Dataset.TaiwanStockIndustryChainMoneyFlow,
            start_date=date,
            timeout=timeout,
        )
        return industry_chain_money_flow

    def cnn_fear_greed_index(
        self,
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 恐懼與貪婪指數
        :param start_date (str): 日期("2018-01-01")
        :param end_date (str): 日期("2018-01-02")
        :param timeout (int): timeout seconds, default None

        :return: 恐懼與貪婪指數 CnnFearGreedIndex
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column fear_greed (str): 恐懼貪婪指數
        :rtype column fear_greed_emotion (str): 恐懼貪婪情緒
        """
        cnn_fear_greed_index = self.get_data(
            dataset=Dataset.CnnFearGreedIndex,
            timeout=timeout,
            start_date=start_date,
            end_date=end_date,
        )
        return cnn_fear_greed_index

    def taiwan_stock_every5seconds_index(
        self,
        data_id: str = "",
        date: str = "",
        timeout: int = None,
        use_async: bool = False,
        data_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 每5秒指數統計
        :param data_id (str): 產業代號("Automobile")
        :param date (str): 日期("2018-01-01")
        :param timeout (int): timeout seconds, default None

        :return: 每5秒指數統計 TaiwanStockEvery5SecondsIndex
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column time (str): 時間
        :rtype column stock_id (str): 產業代碼
        :rtype column price (float): 價格
        """
        taiwan_stock_every5seconds_index = self.get_data(
            dataset=Dataset.TaiwanStockEvery5SecondsIndex,
            data_id=data_id,
            timeout=timeout,
            start_date=date,
            use_async=use_async,
            data_id_list=data_id_list,
        )
        return taiwan_stock_every5seconds_index

    def taiwan_stock_trading_date(
        self,
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 台灣交易日日期
        :param start_date (str): 日期("2025-01-01")
        :param end_date (str): 日期("2025-02-01")
        :param timeout (int): timeout seconds, default None

        :return: 台灣交易日日期 TaiwanStockTradingDate
        :rtype pd.DataFrame
        :rtype column date (str): 交易日期
        """
        taiwan_stock_trading_date = self.get_data(
            dataset=Dataset.TaiwanStockTradingDate,
            timeout=timeout,
            start_date=start_date,
            end_date=end_date,
        )
        return taiwan_stock_trading_date

    def taiwan_stock_info_with_warrant_summary(
        self,
        start_date: str = "",
        end_date: str = "",
        stock_id: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 台股權證標的對照表
        :param start_date (str): 日期("2025-01-01")
        :param end_date (str): 日期("2026-02-01")
        :param stock_id (str): 權證代號("2330")
        :param timeout (int): timeout seconds, default None

        :return: 台股權證標的對照表 TaiwanStockInfoWithWarrantSummary
        :rtype pd.DataFrame
        :rtype column stock_id (str): 股票代碼
        :rtype column date (str): 上市日期
        :rtype column close (float): 收盤價
        :rtype column target_stock_id (str): 標的股票代碼
        :rtype column target_close (float): 標的收盤價
        :rtype column type (str): 權證類型
        :rtype column fulfillment_method (str): 履約方式
        :rtype column end_date (str): 最後交易日
        :rtype column fulfillment_start_date (str): 履約開始日
        :rtype column fulfillment_end_date (str): 履約截止日
        :rtype column exercise_ratio (float): 行使比例
        :rtype column fulfillment_price (float): 履約價格
        """
        taiwan_stock_info_with_warrant_summary = self.get_data(
            dataset=Dataset.TaiwanStockInfoWithWarrantSummary,
            data_id=stock_id,
            timeout=timeout,
            start_date=start_date,
            end_date=end_date,
        )
        return taiwan_stock_info_with_warrant_summary

    def taiwan_stock_split_price(
        self,
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 台股分割後參考價
        :param start_date (str): 日期("2025-01-01")
        :param end_date (str): 日期("2026-02-01")
        :param timeout (int): timeout seconds, default None

        :return: 台股分割後參考價 TaiwanStockSplitPrice
        :rtype pd.DataFrame
        :rtype column date (str): 分割日期
        :rtype column stock_id (str): 股票代碼
        :rtype column type (str): 分割類型
        :rtype column before_price (float): 分割前價格
        :rtype column after_price (float): 分割後價格
        :rtype column max_price (float): 分割後最高價
        :rtype column min_price (float): 分割後最低價
        :rtype column open_price (float): 分割後開盤價
        """
        taiwan_stock_split_price = self.get_data(
            dataset=Dataset.TaiwanStockSplitPrice,
            timeout=timeout,
            start_date=start_date,
            end_date=end_date,
        )
        return taiwan_stock_split_price

    def taiwan_stock_par_value_change(
        self,
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 台灣股票變更面額恢復買賣參考價格
        :param start_date (str): 日期("2025-01-01")
        :param end_date (str): 日期("2025-02-01")
        :param timeout (int): timeout seconds, default None

        :return: 台灣股票變更面額恢復買賣參考價格 TaiwanStockParValueChange
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column stock_id (str): 股票代碼
        :rtype column stock_name (str): 股票名稱
        :rtype column before_close (float): 停止買賣前收盤價格
        :rtype column after_ref_close (float): 恢復買賣參考價
        :rtype column after_ref_max (float): 漲停價格
        :rtype column after_ref_min (float): 跌停價格
        :rtype column after_ref_open (float): 開盤競價基準
        """
        taiwan_stock_par_value_change = self.get_data(
            dataset=Dataset.TaiwanStockParValueChange,
            timeout=timeout,
            start_date=start_date,
            end_date=end_date,
        )
        return taiwan_stock_par_value_change

    def taiwan_stock_suspended(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 台股暫停交易公告
        :param stock_id (str): 股票代號
        :param start_date (str): 日期("2017-04-01")
        :param end_date (str): 日期("2025-01-01")
        :param timeout (int): timeout seconds, default None

        :return: 台股暫停交易公告 TaiwanStockSuspended
        :rtype pd.DataFrame
        :rtype column date (str): 暫停交易日期
        :rtype column stock_id (str): 股票代碼
        :rtype column suspension_time (str): 暫停交易時間
        :rtype column resumption_date (str): 恢復交易日期
        :rtype column resumption_time (str): 恢復交易時間
        """
        taiwan_stock_suspended = self.get_data(
            dataset=Dataset.TaiwanStockSuspended,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
        )
        return taiwan_stock_suspended

    def taiwan_stock_day_trading_suspension(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 暫停先賣後買當沖預告表
        :param stock_id (str): 股票代號
        :param start_date (str): 日期("2024-12-01")
        :param end_date (str): 日期("2025-01-01")
        :param timeout (int): timeout seconds, default None

        :return: 暫停先賣後買當沖預告表 TaiwanStockDayTradingSuspension
        :rtype pd.DataFrame
        :rtype column stock_id (str): 股票代碼
        :rtype column date (str): 停止先賣後買開始日
        :rtype column end_date (str): 停止先賣後買結束日
        :rtype column reason (str): 原因
        """
        taiwan_stock_day_trading_suspension = self.get_data(
            dataset=Dataset.TaiwanStockDayTradingSuspension,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
        )
        return taiwan_stock_day_trading_suspension

    def taiwan_stock_day_trading_borrowing_fee_rate(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 現股當日沖銷券差借券費率
        :param stock_id (str): 股票代號("2330")
        :param start_date (str): 開始日期("2024-12-01")
        :param end_date (str): 結束日期("2025-01-01")
        :param timeout (int): timeout seconds, default None

        :return: 現股當日沖銷券差借券費率 TaiwanStockDayTradingBorrowingFeeRate
        :rtype pd.DataFrame
        :rtype column stock_id (str): 股票代碼
        :rtype column date (str): 日期
        :rtype column SecuritiesLendingFeeRate (float): 借券費率
        """
        taiwan_stock_day_trading_borrowing_fee_rate = self.get_data(
            dataset=Dataset.TaiwanStockDayTradingBorrowingFeeRate,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
        )
        return taiwan_stock_day_trading_borrowing_fee_rate

    def taiwan_stock_broker_daily_concentration(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 每日個股主力集中度
        :param stock_id (str): 股票代號("2330")
        :param start_date (str): 開始日期("2024-01-01")
        :param end_date (str): 結束日期("2024-01-31")
        :param timeout (int): timeout seconds, default None

        :return: 每日個股主力集中度 TaiwanStockBrokerDailyConcentration
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column stock_id (str): 股票代號
        :rtype column top_k (int): 前 K 大（目前固定為 15）
        :rtype column top_buy_volume (int): 前 top_k 大買超券商買超股數總和（股）
        :rtype column top_sell_volume (int): 前 top_k 大賣超券商賣超股數總和（股，正值）
        """
        return self.get_data(
            dataset=Dataset.TaiwanStockBrokerDailyConcentration,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
        )

    def taiwan_stock_convertible_bond_monthly_analysis(
        self,
        cb_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 可轉換公司債月份分析表
        :param cb_id (str): 可轉債代號("11011")
        :param start_date (str): 起始日期("2026-05-01")
        :param end_date (str): 結束日期("2026-05-02")
        :param timeout (int): timeout seconds, default None

        :return: 可轉換公司債月份分析表 TaiwanStockConvertibleBondMonthlyAnalysis
        :rtype pd.DataFrame
        :rtype column cb_id (str): 可轉債代號
        :rtype column cb_name (str): 可轉債名稱
        :rtype column cb_name_en (str): 可轉債英文名稱
        :rtype column custody_balance (int): 保管餘額
        :rtype column last_month_balance (int): 上月餘額
        :rtype column change (int): 增減
        :rtype column change_percent (float): 增減百分比
        :rtype column issued_units (int): 發行單位數
        :rtype column custody_accounts (int): 保管戶數
        :rtype column pledged_units (int): 設質單位數
        :rtype column date (str): 日期
        """
        taiwan_stock_convertible_bond_monthly_analysis = self.get_data(
            dataset=Dataset.TaiwanStockConvertibleBondMonthlyAnalysis,
            data_id=cb_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
        )
        return taiwan_stock_convertible_bond_monthly_analysis

    def taiwan_stock_convertible_bond_put_provision(
        self,
        cb_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 可轉債賣回權時程（含未來已公告場次）
        :param cb_id (str): 可轉債代號("14773")
        :param start_date (str): 起始日期("2011-06-01")
        :param end_date (str): 結束日期("2011-06-30")，可設未來日期查詢即將到來的賣回場次
        :param timeout (int): timeout seconds, default None

        :return: 可轉債賣回權時程 TaiwanStockConvertibleBondPutProvision
        :rtype pd.DataFrame
        :rtype column date (str): 賣回基準日
        :rtype column cb_id (str): 可轉債代號
        :rtype column cb_name (str): 可轉債名稱
        :rtype column PutPrice (float): 賣回金額
        :rtype column PutYieldRate (float): 賣回收益率
        """
        taiwan_stock_convertible_bond_put_provision = self.get_data(
            dataset=Dataset.TaiwanStockConvertibleBondPutProvision,
            data_id=cb_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
        )
        return taiwan_stock_convertible_bond_put_provision

    def taiwan_option_vix(
        self,
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """get 臺指選擇權波動率指數
        :param start_date (str): 起始日期("2024-01-01")
        :param end_date (str): 結束日期("2024-12-31")
        :param timeout (int): timeout seconds, default None

        :return: 臺指選擇權波動率指數 TaiwanOptionVix
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column time (str): 時間
        :rtype column vix (float): 波動率指數
        """
        taiwan_option_vix = self.get_data(
            dataset=Dataset.TaiwanOptionVix,
            data_id="",
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
        )
        return taiwan_option_vix

    def taiwan_asset_swap_fixed_income_daily(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 資產交換固定收益日成交資訊
        :param stock_id: 股票代號("17172")
        :param start_date (str): 起始日期("2025-01-01")
        :param end_date (str): 結束日期("2025-12-31")
        :param timeout (int): timeout seconds, default None

        :return: 資產交換固定收益日成交資訊 TaiwanAssetSwapFixedIncomeDaily
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column stock_id (str): 股票代碼
        :rtype column stock_name (str): 股票名稱
        :rtype column notional_amount (int): 名目本金
        :rtype column number_of_transactions (int): 成交筆數
        :rtype column rate_lowest (float): 最低利率
        :rtype column rate_highest (float): 最高利率
        :rtype column rate_average (float): 平均利率
        :rtype column contract_term_years (float): 合約期間(年)
        """
        data = self.get_data(
            dataset=Dataset.TaiwanAssetSwapFixedIncomeDaily,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return data

    def taiwan_asset_swap_option_daily(
        self,
        stock_id: str = "",
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        use_async: bool = False,
        stock_id_list: typing.List[str] = None,
    ) -> pd.DataFrame:
        """get 資產交換選擇權日成交資訊
        :param stock_id: 股票代號("17172")
        :param start_date (str): 起始日期("2025-01-01")
        :param end_date (str): 結束日期("2025-12-31")
        :param timeout (int): timeout seconds, default None

        :return: 資產交換選擇權日成交資訊 TaiwanAssetSwapOptionDaily
        :rtype pd.DataFrame
        :rtype column date (str): 日期
        :rtype column stock_id (str): 股票代碼
        :rtype column stock_name (str): 股票名稱
        :rtype column notional_amount (int): 名目本金
        :rtype column number_of_transactions (int): 成交筆數
        :rtype column premium_lowest (float): 最低權利金
        :rtype column premium_highest (float): 最高權利金
        :rtype column premium_average (float): 平均權利金
        :rtype column contract_term_years (float): 合約期間(年)
        """
        data = self.get_data(
            dataset=Dataset.TaiwanAssetSwapOptionDaily,
            data_id=stock_id,
            start_date=start_date,
            end_date=end_date,
            timeout=timeout,
            use_async=use_async,
            data_id_list=stock_id_list,
        )
        return data

    @staticmethod
    def _require_data_id(
        dataset: str,
        id_name: str,
        data_id: str,
        data_id_list: typing.List[str] = None,
    ) -> None:
        """逐筆 / 分K 資料必須指定代號, 不支援不帶代號一次查詢所有商品
        一次取得特定日期所有資料, 請用 use_object=True (限 sponsorpro)
        """
        if not data_id and not data_id_list:
            dataset = getattr(dataset, "value", dataset)
            raise ValueError(
                f"{dataset} 必須指定 {id_name}; "
                f"一次取得特定日期所有資料, 請使用 use_object=True (限 sponsorpro)"
            )

    def _get_stock_id_list(
        self, date: str, timeout: int = None
    ) -> typing.List[str]:
        """A helper function that returns all stock IDs with volume > 0 for specific date.
        :param date (str): 日期("2025-01-01")
        :param timeout (int): timeout seconds, default None

        :return: list[str]
        """
        stock_info = self.taiwan_stock_info(timeout=timeout)
        type_mask = stock_info["type"].isin(["twse", "tpex"])
        industry_category_mask = stock_info["industry_category"].isin(
            ["大盤", "Index", "所有證券"]
        )
        stock_id_mask = stock_info["stock_id"].isin(["TAIEX", "TPEx"])
        stock_info = stock_info[
            type_mask & (~industry_category_mask) & (~stock_id_mask)
        ]
        taiwan_stock_price_df = self.taiwan_stock_daily(start_date=date)
        taiwan_stock_price_df = taiwan_stock_price_df[
            ["stock_id", "Trading_Volume"]
        ]
        taiwan_stock_price_df = taiwan_stock_price_df[
            taiwan_stock_price_df["Trading_Volume"] > 0
        ]
        stock_info = stock_info.merge(
            taiwan_stock_price_df, how="inner", on=["stock_id"]
        )
        return stock_info["stock_id"].unique().tolist()


class Feature:
    def __init__(self, data_loader: DataLoader):
        self.data_loader = data_loader

    def get_stock_params(
        self,
        stock_data: pd.DataFrame,
    ) -> typing.Tuple[str, str, str]:
        stock_data["date"] = stock_data["date"].astype(str)
        stock_id = stock_data["stock_id"].values[0]
        start_date = min(stock_data["date"])
        end_date = max(stock_data["date"])
        return stock_id, start_date, end_date

    def add_kline_institutional_investors(
        self, stock_data: pd.DataFrame
    ) -> pd.DataFrame:
        stock_id, start_date, end_date = self.get_stock_params(stock_data)
        institutional_investors_df = (
            self.data_loader.taiwan_stock_institutional_investors(
                stock_id=stock_id, start_date=start_date, end_date=end_date
            )
        )
        # 外資
        foreign_investor_df = institutional_investors_df.loc[
            institutional_investors_df["name"] == "Foreign_Investor",
            ["date", "buy", "sell"],
        ]
        foreign_investor_df["Foreign_Investor_diff"] = (
            foreign_investor_df["buy"] - foreign_investor_df["sell"]
        )
        # 投信
        investment_trust_df = institutional_investors_df.loc[
            institutional_investors_df["name"] == "Investment_Trust",
            ["date", "buy", "sell"],
        ]
        investment_trust_df["Investment_Trust_diff"] = (
            investment_trust_df["buy"] - investment_trust_df["sell"]
        )
        foreign_investor_df = foreign_investor_df.drop(["buy", "sell"], axis=1)
        investment_trust_df = investment_trust_df.drop(["buy", "sell"], axis=1)
        stock_data = stock_data.merge(foreign_investor_df, on="date").merge(
            investment_trust_df, on="date"
        )
        return stock_data

    def add_kline_margin_purchase_short_sale(
        self, stock_data: pd.DataFrame
    ) -> pd.DataFrame:
        stock_id, start_date, end_date = self.get_stock_params(stock_data)
        margin_purchase_short_sale_df = (
            self.data_loader.taiwan_stock_margin_purchase_short_sale(
                stock_id=stock_id, start_date=start_date, end_date=end_date
            )
        )
        # 融資
        margin_purchase_df = margin_purchase_short_sale_df[
            ["date", "MarginPurchaseBuy", "MarginPurchaseSell"]
        ].copy()
        margin_purchase_df["Margin_Purchase_diff"] = (
            margin_purchase_df["MarginPurchaseBuy"]
            - margin_purchase_df["MarginPurchaseSell"]
        )
        # 融券
        short_sale_df = margin_purchase_short_sale_df[
            ["date", "ShortSaleBuy", "ShortSaleSell"]
        ].copy()
        short_sale_df["Short_Sale_diff"] = (
            short_sale_df["ShortSaleBuy"] - short_sale_df["ShortSaleSell"]
        )
        margin_purchase_df = margin_purchase_df.drop(
            ["MarginPurchaseBuy", "MarginPurchaseSell"], axis=1
        )
        short_sale_df = short_sale_df.drop(
            ["ShortSaleBuy", "ShortSaleSell"], axis=1
        )
        stock_data = stock_data.merge(margin_purchase_df, on="date").merge(
            short_sale_df, on="date"
        )
        return stock_data
