# FinMind Dataset Reference

Complete dataset list with column details, tier requirements, and parameter specifications.

## Table of Contents

- [Taiwan Market - Technical (22 datasets)](#taiwan-market---technical)
- [Taiwan Market - Chip / Institutional (24 datasets)](#taiwan-market---chip--institutional)
- [Taiwan Market - Fundamental (13 datasets)](#taiwan-market---fundamental)
- [Taiwan Market - Derivative (23 datasets)](#taiwan-market---derivative)
- [Taiwan Market - Real-Time (4 datasets, Sponsor)](#taiwan-market---real-time)
- [Taiwan Market - Convertible Bond (6 datasets)](#taiwan-market---convertible-bond)
- [Taiwan Market - Others (5 datasets)](#taiwan-market---others)
- [International Markets (8 datasets)](#international-markets)
- [Global Economic Data (6 datasets)](#global-economic-data)

## Tier Legend

- **Free**: No data_id required
- **Free(w/ data_id)**: Free when querying a specific stock; Backer/Sponsor to query all stocks (omit data_id)
- **Backer**: Requires Backer tier or above
- **Sponsor**: Requires Sponsor tier or above
- **Sponsor Pro**: Requires Sponsor Pro tier

## Parameter Notes

- `start_date` / `end_date`: Format `YYYY-MM-DD`
- Datasets marked "single day" only accept `start_date` (no end_date range)
- To query all stocks for a date: omit `data_id`, provide only `start_date` (requires Backer/Sponsor)
- 整日全市場批次下載（**Sponsor Pro**）：`TaiwanStockPriceTick`、`TaiwanStockKBar`、`TaiwanFuturesTick`、`TaiwanFuturesKBar`、`TaiwanOptionTick`、`TaiwanStockTradingDailyReportSecIdAgg` 這類 "single day" 資料，Sponsor Pro 會員可一次下載「整日、全市場」parquet，免逐檔指定 `data_id`（透過 signed URL 物件下載，逐交易日提供，歷史資料亦可下載）。Endpoint：`GET /api/v4/storage_objects?dataset=<Dataset>&date=YYYY-MM-DD`；或用 FinMind Python SDK 的 `use_object=True`（`taiwan_stock_tick` / `taiwan_stock_kbar` / `taiwan_futures_tick` / `taiwan_futures_kbar` / `taiwan_option_tick` / `taiwan_stock_trading_daily_report_secid_agg`（以 `start_date` 指定日期）），例：`api.taiwan_stock_kbar(date="2019-01-02", use_object=True)`。各資料集整日檔案最早可取得日（實打驗證）：`TaiwanStockPriceTick` 2018-12-07、`TaiwanStockKBar` 2019-01-02、`TaiwanFuturesTick` 2011-01-03、`TaiwanFuturesKBar` 2011-01-03、`TaiwanOptionTick` 2011-01-03（2019-01-16 ~ 2019-06-30 不完整）、`TaiwanStockTradingDailyReportSecIdAgg` 2021-06-30；非交易日沒有整日檔案、回 404 屬正常。

## Data Caveats (注意事項)

### Emerging-board (興櫃) quirks

Normal market-structure behavior, **not** missing/corrupt data. Listed (twse) / OTC (tpex) stocks are unaffected.

- **TaiwanStockPrice / TaiwanStockPriceAdj — emerging `open`**: For emerging stocks, `open` is the previous-day average price (前日均價) from TPEx, not an opening price, so it can fall outside `[min, max]` on volatile days. `max`/`min`/`close` (day high/low/last) are correct. Note `TaiwanStockInfo.type` reflects the *current* market, so a stock that later moved to TWSE/TPEx no longer shows its earlier emerging period.
- **TaiwanStockTradingDailyReport — emerging dealer `price=0`**: For emerging stocks, the recommending dealer (market maker; `securities_trader_id` ends with `T`) quotes two-way across many price levels, so that branch row's `price` is `0` (`buy`/`sell` share counts are still correct).

### Point-in-time use of fundamental data

Applies to **all** markets (twse / tpex / emerging alike). The `date` column is not a general-purpose data availability timestamp:

- **TaiwanStockFinancialStatements / TaiwanStockBalanceSheet / TaiwanStockCashFlowsStatement**: `date` is the end of the reporting period, not the date when the filing became public. These datasets do not include a disclosure timestamp.
- **TaiwanStockMonthRevenue**: `revenue_year` and `revenue_month` identify the reporting month. The SDK queries the data by a `date` normalized to the first day of the following month; this value is not the exact announcement time. `create_time` is returned but is **empty for essentially all historical rows** (it only starts being populated in recent months, and even there it is sparse), and where present it looks like an ingest timestamp rather than the official announcement time — so treat it as unusable for historical point-in-time work.

For point-in-time research or backtests, do not join these datasets to market data on `date` alone. Use the official announcement timestamp when available, or apply and document a conservative availability lag. Preserve the retrieval time if later revisions also need to be tracked.

---

## Taiwan Market - Technical

| Dataset | Description | Tier | Params | Key Columns |
|---------|------------|------|--------|-------------|
| TaiwanStockInfo | 台股總覽 | Free | dataset only | industry_category, stock_id, stock_name, type, date |
| TaiwanStockIndustryCategoryHistory | 產業類別歷程（2016-01-26~now，興櫃 2018-07-19~now；變更日落在上一段 end_date 之後、本段 start_date 之前（含）；最後一段＝現行分類） | Free | data_id (optional, omit for all stocks; no date filter) | stock_id, seq, stock_name, type, industry_category, start_date, end_date |
| TaiwanStockInfoWithWarrant | 台股總覽含權證 | Free | dataset only | industry_category, stock_id, stock_name, type, date |
| TaiwanStockInfoWithWarrantSummary | 台股權證標的對照表 | Sponsor | data_id, start_date | stock_id, date, close, target_stock_id, target_close, type, exercise_ratio, fulfillment_price |
| TaiwanStockTradingDate | 台股交易日 | Free | dataset only | date |
| TaiwanStockPrice | 股價日成交資訊 | Free(w/ data_id) | data_id, start_date, end_date | date, stock_id, Trading_Volume, Trading_money, open, max, min, close, spread, Trading_turnover |
| TaiwanStockPriceAdj | 還原股價 | Free(w/ data_id) | data_id, start_date, end_date | date, stock_id, Trading_Volume, Trading_money, open, max, min, close, spread, Trading_turnover |
| TaiwanStockPriceTick | 歷史逐筆交易 | Backer | data_id, start_date (single day) | date, stock_id, deal_price, volume, Time, TickType |
| TaiwanStockPER | PER/PBR | Free | data_id, start_date, end_date | date, stock_id, dividend_yield, PER, PBR |
| TaiwanStockStatisticsOfOrderBookAndTrade | 每5秒委託成交統計 | Free | start_date (single day) | Time, TotalBuyOrder, TotalBuyVolume, TotalSellOrder, TotalSellVolume, TotalDealVolume, TotalDealMoney, date |
| TaiwanVariousIndicators5Seconds | 台股加權指數 | Free | start_date (single day) | date, TAIEX |
| TaiwanStockDayTrading | 當沖交易 (2014-01-01~now) | Free(w/ data_id) | data_id, start_date, end_date | stock_id, date, BuyAfterSale, Volume, BuyAmount, SellAmount |
| TaiwanStockTotalReturnIndex | 報酬指數 | Free | data_id(TAIEX/TPEx), start_date, end_date | price, stock_id, date |
| TaiwanStock10Year | 十年線 | Backer | data_id, start_date, end_date | date, stock_id, close |
| TaiwanStockKBar | 分K資料 | Sponsor | data_id, start_date (single day) | date, minute, stock_id, open, high, low, close, volume |
| TaiwanStockWeekPrice | 週K | Backer | data_id, start_date, end_date | stock_id, yweek, max, min, trading_volume, trading_money, date, close, open, spread |
| TaiwanStockMonthPrice | 月K | Backer | data_id, start_date, end_date | stock_id, ymonth, max, min, trading_volume, trading_money, date, close, open, spread |
| TaiwanStockEvery5SecondsIndex | 每5秒指數統計 | Backer | start_date (single day) | date, time, stock_id, price, kind |
| TaiwanStockSuspended | 暫停交易公告 | Backer | start_date, end_date | stock_id, date, suspension_time, resumption_date |
| TaiwanStockDayTradingSuspension | 暫停先賣後買當沖 | Backer | start_date, end_date | stock_id, date, end_date, reason |
| TaiwanStockPriceLimit | 每日漲跌停價 (2000-01-01~now) | Free(w/ data_id) | data_id, start_date | date, stock_id, reference_price, limit_up, limit_down |
| TaiwanStockAfterHoursFixedPriceTrading | 盤後定價交易（上市 2004-12-24~now，上櫃自 2011-01-03；volume/unfilled_*_volume 單位：張） | Backer | date, stock_id, market, price, volume, trading_turnover, trading_money, unfilled_buy_volume, unfilled_sell_volume |

## Taiwan Market - Chip / Institutional

| Dataset | Description | Tier | Key Columns |
|---------|------------|------|-------------|
| TaiwanStockMarginPurchaseShortSale | 融資融券 | Free(w/ data_id) | date, stock_id, MarginPurchaseBuy/Sell/TodayBalance, ShortSaleBuy/Sell/TodayBalance |
| TaiwanStockTotalMarginPurchaseShortSale | 整體市場融資融券 | Free | TodayBalance, YesBalance, buy, date, name, Return, sell |
| TaiwanStockTotalMarginPurchaseShortSaleTPEx | 上櫃整體市場融資融券 (2003-08-01~now；MarginPurchase/ShortSale 單位張、MarginPurchaseMoney 單位元) | Free | TodayBalance, YesBalance, buy, date, name, Return, sell |
| TaiwanStockInstitutionalInvestorsBuySell | 三大法人買賣 | Free(w/ data_id) | date, stock_id, buy, name, sell |
| TaiwanStockTotalInstitutionalInvestors | 整體三大法人 | Free | buy, date, name, sell |
| TaiwanStockTotalInstitutionalInvestorsTPEx | 上櫃整體市場三大法人 (2007-01-02~now) | Free | name, buy, sell, date |
| TaiwanStockShareholding | 外資持股 | Free(w/ data_id) | date, stock_id, ForeignInvestmentShares, ForeignInvestmentSharesRatio |
| TaiwanStockHoldingSharesPer | 股權持股分級 | Backer | date, stock_id, HoldingSharesLevel, people, percent, unit |
| TaiwanStockSecuritiesLending | 借券成交 | Free(w/ data_id) | date, stock_id, transaction_type, volume, fee_rate, close |
| TaiwanStockMarginShortSaleSuspension | 暫停融券賣出 | Free(w/ data_id) | stock_id, date, end_date, reason |
| TaiwanDailyShortSaleBalances | 信用額度總量管制餘額 | Free(w/ data_id) | stock_id, MarginShortSales*, SBLShortSales*, date |
| TaiwanSecuritiesTraderInfo | 證券商資訊 | Free | securities_trader_id, securities_trader, date, address, phone |
| TaiwanStockTradingDailyReport | 分點資料 (special endpoint) | Sponsor | securities_trader, price, buy, sell, securities_trader_id, stock_id, date |
| TaiwanStockWarrantTradingDailyReport | 權證分點資料 (special endpoint) | Sponsor | securities_trader, price, buy, sell, securities_trader_id, stock_id, date |
| TaiwanstockGovernmentBankBuySell | 八大行庫買賣 | Sponsor | date, stock_id, buy_amount, sell_amount, buy, sell, bank_name |
| TaiwanTotalExchangeMarginMaintenance | 大盤融資維持率 | Backer | date, TotalExchangeMarginMaintenance |
| TaiwanStockTradingDailyReportSecIdAgg | 券商分點統計 (2021-06-30~now, special endpoint) | Sponsor | securities_trader, securities_trader_id, stock_id, date, buy_volume, sell_volume, buy_price, sell_price |
| TaiwanStockDispositionSecuritiesPeriod | 處置有價證券 | Backer | date, stock_id, stock_name, disposition_cnt, condition, measure, period_start, period_end |
| TaiwanStockBlockTrade | 鉅額交易日成交資訊（逐筆，2005-04-04~now） | Sponsor | date, stock_id, trade_type, price, volume, trading_money |
| TaiwanStockLoanCollateralBalance | 借貸款項擔保品餘額表（37 欄位，2006-10-02~now） | Sponsor | date, stock_id, market, Margin*, SecuritiesFirmLoan*, UnrestrictedLoan*, SecuritiesFinanceSecuredLoan*, SettlementMargin* (PreviousDayBalance/Buy/Sell/CashRedemption/Replacement/CurrentDayBalance/NextDayQuota) |
| TaiwanStockActiveETFInfo | 主動式ETF清單 | Free | date, stock_id, stock_name, category, type |
| TaiwanStockActiveETFHolding | 主動式ETF每日持股明細（上市+上櫃，2025-05-05~now） | Sponsor | date, stock_id (ETF代號), component_stock_id, component_stock_name, asset_type, shares, weight, market_value, currency |
| TaiwanStockActiveETFHoldingChange | 主動式ETF每日持股異動／買賣（相鄰交易日持股差分，上市+上櫃，2025-05-05~now） | Sponsor | date, stock_id (ETF代號), component_stock_id, component_stock_name, buy (當日買進股數), sell (當日賣出股數) |
| TaiwanStockIndustryChainMoneyFlow | 台股產業鏈資金流向（每日各產業鏈/子產業成交彙總，sub_industry="" 為產業鏈總計列；一檔可屬多鏈、佔比加總>100%；1992-01-04~now） | Sponsor | date, industry, sub_industry, stock_count, trading_volume, trading_money, trading_money_pct |
| TaiwanStockMarginMaintenance | 個股融資維持率（估算指標，無官方真值；上市 2001-01-05~now、上櫃 2007-01-04~now） | Sponsor | date, stock_id, margin_balance, margin_cost, margin_ratio, margin_maintenance |

## Taiwan Market - Fundamental

| Dataset | Description | Tier | Key Columns |
|---------|------------|------|-------------|
| TaiwanStockFinancialStatements | 綜合損益表 | Free(w/ data_id) | date, stock_id, type, value, origin_name |
| TaiwanStockBalanceSheet | 資產負債表 | Free(w/ data_id) | date, stock_id, type, value, origin_name |
| TaiwanStockCashFlowsStatement | 現金流量表 | Free(w/ data_id) | date, stock_id, type, value, origin_name |
| TaiwanStockDividend | 股利政策 | Free(w/ data_id) | date, stock_id, CashEarningsDistribution, StockEarningsDistribution, CashExDividendTradingDate |
| TaiwanStockDividendResult | 除權除息結果 | Free(w/ data_id) | date, stock_id, before_price, after_price, stock_and_cache_dividend |
| TaiwanStockMonthRevenue | 月營收 | Free(w/ data_id) | date, stock_id, country, revenue, revenue_month, revenue_year, create_time |
| TaiwanStockCapitalReductionReferencePrice | 減資恢復買賣參考價 | Free | date, stock_id, PostReductionReferencePrice, ReasonforCapitalReduction |
| TaiwanStockMarketValue | 股價市值 | Backer | date, stock_id, market_value |
| TaiwanStockDelisting | 下市櫃 | Free | date, stock_id, stock_name, market, reason, transfer_date, date_source |
| TaiwanStockMarketValueWeight | 市值比重 | Backer | rank, stock_id, stock_name, weight_per, date, type |
| TaiwanStockSplitPrice | 分割後參考價 | Free | date, stock_id, type, before_price, after_price |
| TaiwanStockParValueChange | 變更面額恢復買賣參考價 | Free | date, stock_id, stock_name, before_close, after_ref_close |
| TaiwanStockFinancialReportFile | 台股財報與年報 PDF（僅提供單檔下載，`/api/v4/data` 不支援此資料集。下載：`/api/v4/storage_objects` 帶 dataset、data_id、year、quarter（1~4）、report_category（financial_report 財務報告書／annual_report 股東會年報，annual_report 只有 quarter=4），307 轉址後一次下載一個檔案，該期無檔回 404；SDK：`content = api.taiwan_stock_financial_report_file_download(stock_id="2330", year=2025, quarter=4, report_category="annual_report")` 回 bytes，`open(path, "wb").write(content)` 存檔，無檔時丟 Exception（訊息含 "status: 404"）；檔案多為 PDF，少數 2013 年財報為 Word（.doc）；財報 2013 Q1~now、年報 2013~now） | Sponsor Pro | （下載檔案本身，無欄位） |

## Taiwan Market - Derivative

| Dataset | Description | Tier | Key Columns |
|---------|------------|------|-------------|
| TaiwanFutOptDailyInfo | 期貨選擇權總覽 | Free | code, type, name |
| TaiwanFuturesDaily | 期貨日成交 | Free(w/ data_id) | date, futures_id, contract_date, open, max, min, close, volume, settlement_price, open_interest, best_bid, best_ask |
| TaiwanOptionDaily | 選擇權日成交 | Free(w/ data_id) | date, option_id, contract_date, strike_price, call_put, open, max, min, close, volume, best_bid, best_ask |
| TaiwanFuturesTick | 期貨交易明細 | Backer | contract_date, date, futures_id, price, volume |
| TaiwanFuturesKBar | 期貨分K | Sponsor | data_id (futures_id), start_date (single day) | date, futures_id, contract_date, minute, open, high, low, close, volume |
| TaiwanOptionTIck | 選擇權交易明細 | Backer | ExercisePrice, PutCall, contract_date, date, option_id, price, volume |
| TaiwanFuturesInstitutionalInvestors | 期貨三大法人 | Free(w/ data_id) | name, date, institutional_investors, long/short_deal_volume/amount |
| TaiwanOptionInstitutionalInvestors | 選擇權三大法人 | Free(w/ data_id) | name, date, call_put, institutional_investors, long/short_deal_volume/amount |
| TaiwanFuturesInstitutionalInvestorsAfterHours | 期貨夜盤三大法人 | Backer | futures_id, date, institutional_investors, long/short_deal_volume/amount |
| TaiwanOptionInstitutionalInvestorsAfterHours | 選擇權夜盤三大法人 | Backer | option_id, date, call_put, institutional_investors, long/short_deal_volume/amount |
| TaiwanFuturesDealerTradingVolumeDaily | 期貨各券商每日交易 | Free | date, dealer_code, dealer_name, futures_id, volume |
| TaiwanOptionDealerTradingVolumeDaily | 選擇權各券商每日交易 | Free | date, dealer_code, dealer_name, option_id, volume |
| TaiwanFuturesOpenInterestLargeTraders | 期貨大額交易人未沖銷 | Backer | name, futures_id, buy/sell_top5/10_trader_open_interest, date |
| TaiwanOptionOpenInterestLargeTraders | 選擇權大額交易人未沖銷 | Backer | name, option_id, put_call, buy/sell_top5/10_trader_open_interest, date |
| TaiwanFuturesSpreadTrading | 期貨價差行情 | Backer | date, futures_id, contract_date, open, max, min, close |
| TaiwanFuturesBasis | 期貨標的價與基差（1999-01-05~now；basis＝標的收盤價 − 期貨結算價，期貨高於現貨時為負；basis_per 單位 %；到期日用最後結算價；省略 data_id 只回 start_date 單日全部期貨；不含調整契約、價差組合、夜盤、國外指數／匯率／商品期貨） | Backer | date, futures_id, contract_date, underlying_id, underlying_price, settlement_price, basis, basis_per |
| TaiwanFuturesBlockTradingDailyReport | 期貨鉅額交易買賣日報表（2026-12-24~now；single day，只帶 start_date，data_id 可省略；每列為一家期貨商在一個契約、一個價位的合計，非逐筆成交；代號 999 結尾、名稱帶「自營」為期貨商自營，其餘不能視為期貨商自己的部位；沒有鉅額交易的日子沒有資料） | Backer | date, futures_id, contract_date, price, dealer_code, dealer_name, buy, sell, trading_session |
| TaiwanOptionBlockTradingDailyReport | 選擇權鉅額交易買賣日報表（2026-12-24~now；single day，只帶 start_date，data_id 可省略；每列為一家期貨商在一個契約、一個價位的合計，非逐筆成交；代號 999 結尾、名稱帶「自營」為期貨商自營，其餘不能視為期貨商自己的部位；沒有鉅額交易的日子沒有資料） | Backer | date, option_id, contract_date, strike_price, call_put, price, dealer_code, dealer_name, buy, sell, trading_session |
| TaiwanFuturesFinalSettlementPrice | 期貨最後結算價 | Backer | date, contract_month, futures_id, settlement_price |
| TaiwanOptionFinalSettlementPrice | 選擇權最後結算價 | Backer | date, contract_month, option_id, settlement_price |
| TaiwanOptionVix | 臺指選擇權波動率指數 | Backer | date, time, vix |
| TaiwanAssetSwapFixedIncomeDaily | 資產交換固定收益日成交資訊 | Backer | date, stock_id, stock_name, notional_amount, number_of_transactions, rate_lowest, rate_highest, rate_average, contract_term_years |
| TaiwanAssetSwapOptionDaily | 資產交換選擇權日成交資訊 | Backer | date, stock_id, stock_name, notional_amount, number_of_transactions, premium_lowest, premium_highest, premium_average, contract_term_years |

## Taiwan Market - Real-Time

All real-time datasets require **Sponsor** tier.

`taiwan_stock_tick_snapshot`（台股即時資料）：使用台股即時資料須於 2027-01-31 前在會員中心填寫姓名、電話、地址，逾期未填寫將無法使用（[會員中心](https://finmindtrade.com/analysis/#/account/user)）。

依臺灣證券交易所規範，自 2027-02-01 起，台股即時報價 snapshot 每次請求最多 50 檔，且不再支援不帶 data_id 一次取得全部股票，請改為分批帶入 data_id（每次最多 50 檔）。

| Dataset | Description | Key Columns |
|---------|------------|-------------|
| taiwan_stock_tick_snapshot | 台股即時資訊，含個股、指數、權證（Sponsor 約 10 秒更新；Sponsor Pro 約每秒更新，權證依成交活躍度 1／5／10 秒） | close, high, low, open, volume, total_volume, change_price, change_rate, date, stock_id（Sponsor Pro 另有下表欄位） |
| TaiwanFutOptTickInfo | 期貨選擇權即時總覽 | code, callput, date, name |
| taiwan_futures_snapshot | 期貨即時資訊 | open, high, low, close, volume, total_volume, change_price, change_rate, date, futures_id |
| taiwan_options_snapshot | 選擇權即時資訊 | open, high, low, close, volume, total_volume, change_price, change_rate, date, options_id |

`taiwan_stock_tick_snapshot` Sponsor Pro 會員額外欄位（Sponsor 會員的回應不含這些欄位；指數代號也不含）：

| Column | Type | Description |
|--------|------|-------------|
| yesterday_close | float | 昨收價 |
| limit_up / limit_down | float or null | 漲停價／跌停價（無漲跌停限制時為 null） |
| buy_prices / buy_volumes | list (長度 5) | 委買一～五檔價格／數量 |
| sell_prices / sell_volumes | list (長度 5) | 委賣一～五檔價格／數量 |
| inside_volume / outside_volume | int | 內盤／外盤成交量 |
| after_hours_volume | int | 盤後定價成交量 |
| is_closed | bool | 是否已收盤 |
| odd_lot_date | str | 零股最近成交時間（13:40 後為盤後零股） |
| odd_lot_open / odd_lot_high / odd_lot_low | float | 盤中零股開盤價／最高價／最低價（13:40 後仍為盤中零股） |
| odd_lot_close | float | 零股最新成交價（13:40 後為盤後零股） |
| odd_lot_change_price | float | 盤中零股漲跌 |
| odd_lot_change_rate | float | 盤中零股漲跌幅（%） |
| odd_lot_total_volume | int | 零股累積成交量（股；13:40 後為盤中＋盤後合計） |
| odd_lot_buy_price / odd_lot_buy_volume | float / int | 零股最佳一檔委買價／委買量（股；13:40 後委買價為盤後零股） |
| odd_lot_sell_price / odd_lot_sell_volume | float / int | 零股最佳一檔委賣價／委賣量（股；13:40 後委賣價為盤後零股） |
| odd_lot_is_simulated | bool | 是否為盤中零股試撮 |

五檔欄位在 DataFrame 中每格是 list（或 None），可先排除 None 再展開成五欄：`pd.DataFrame(df["buy_prices"].dropna().tolist())`。程式若要同時支援兩種會員，先檢查欄位是否存在（例如 `"buy_prices" in df.columns`）。

Sponsor Pro 另有上市櫃盤前試撮：08:30~09:00 尚未成交的股票，`close` 為試撮價、`volume` / `total_volume` 為試撮累計量、`date` 為試撮時間、`TickType` 為 0；09:00 開盤後以實際成交為準（尚未成交者 `close` 為昨收、量為 0）。興櫃股票沒有盤前試撮。

Sponsor Pro 另有上市櫃盤中零股（09:00~13:30）：`odd_lot_` 開頭的 13 個欄位為盤中零股行情，成交量與委買賣量單位為股；興櫃股票的 `odd_lot_` 欄位為 null。13:40 後含盤後零股（成交價、時間、最佳一檔委買委賣價為盤後零股，累計成交量為盤中＋盤後合計）；`odd_lot_open` / `odd_lot_high` / `odd_lot_low` 仍為盤中零股的值，收盤後最佳一檔委買委賣量為 0。

### taiwan_stock_tick_snapshot 指數代號（3 碼 data_id，共 91 個）

除個股代號（4 碼）外，`taiwan_stock_tick_snapshot` 的 `data_id` 也支援 3 碼指數代號：

- **大盤系列**：`001` 加權指數(TAIEX), `002` 不含金融, `003` 不含電子, `034` 未含金電股, `101` 櫃買加權(OTC)
- **產業 28 大類（細分）**：`015` 水泥工業, `016` 食品工業, `017` 塑膠工業, `018` 紡織纖維, `019` 電機機械, `020` 電器電纜, `021` 化學生技醫療, `022` 玻璃陶瓷, `023` 造紙工業, `024` 鋼鐵工業, `025` 橡膠工業, `026` 汽車工業, `027` 電子工業, `028` 建材營造, `029` 航運業, `030` 觀光事業, `031` 金融保險, `032` 貿易百貨, `033` 其他, `035` 油電燃氣業, `036` 半導體業, `037` 電腦及週邊設備業, `038` 光電業, `039` 通信網路業, `040` 電子零組件業, `041` 電子通路業, `042` 資訊服務業, `043` 其他電子業
- **產業合併粗分類**：`004` 化學工業, `005` 生技醫療業, `006` 水泥窯製, `007` 食品類股, `008` 塑膠化工, `009` 紡織纖維, `010` 機電類, `011` 造紙類, `012` 建材營造類, `014` 金融保險類
- **主題 / Smart Beta / ESG**：`046` 低碳高息40, `047` 成長高股息, `048` 工業4.0, `049` 半導體收益, `050` 多因子優選成長30, `051` IC設計報酬, `052` 永續價值, `053` ESG中小型, `056/057` 智慧投資多因子30(報酬/指數), `060` 智慧中立, `061` 勞工權益, `062` 電子菁英30報酬, `064` 上市500大報酬, `066/067` 中小型300(報酬/指數), `068` 大蘋果報酬, `069` 存股雙十等權重報酬, `070/087` 漲升股利150(報酬/指數), `071` 中小型公司治理, `072` 臺灣IPO, `073` 價值投資, `074` 臺灣永續, `076` 特選高息低波, `077` 臺灣生技, `079` 中小型A級動能50, `082` 低波動股利精選30, `083` 電子菁英30, `084` 工業菁英30, `085` 藍籌30, `088` 小型股300, `089` 公司治理100, `092` 臺灣高薪100, `093` 寶島股價, `094` 臺灣就業99, `095` 臺灣中型100, `096` 臺灣資訊科技, `097` 臺灣發達, `098` 台灣高股息, `099` 台灣50
- **槓桿 / 反向 / 衍生**：`054` 大蘋果反向一倍, `055` 大蘋果正向兩倍, `058` 加權指數掩護性買權, `059` 台股期貨指數, `090` 電子類反向, `091` 電子類兩倍槓桿

完整對照表：https://finmind.github.io/tutor/TaiwanMarket/IndexCodes/

### taiwan_stock_tick_snapshot 權證（6 碼 data_id）

`data_id` 也支援 6 碼權證代號（例 `030001`、`05170T`、`04609T`），請以字串傳入、保留開頭的 0：

- 欄位與個股完全相同：Sponsor 會員 20 欄（約 10 秒更新），Sponsor Pro 會員另有上表額外欄位（五檔等）。
- 可與個股混在同一個 list 查詢，回傳順序同請求，例 `stock_id=["2330", "030001", "05170T"]`。
- 不帶 `data_id`（一次拿全部）時只回個股，**不含權證**；權證須帶 `data_id` 查詢。
- Sponsor Pro 權證更新頻率依成交活躍度分級：最近 300 秒內有成交約每秒、近 5 個交易日有成交約 5 秒、其餘約 10 秒。

## Taiwan Market - Convertible Bond

All convertible bond datasets require **Backer** or **Sponsor** tier.

| Dataset | Description | Key Columns |
|---------|------------|-------------|
| TaiwanStockConvertibleBondInfo | 可轉債總覽 | cb_id, cb_name, InitialDateOfConversion, DueDateOfConversion |
| TaiwanStockConvertibleBondDaily | 可轉債日成交 | cb_id, cb_name, close, open, max, min, volume, date |
| TaiwanStockConvertibleBondInstitutionalInvestors | 可轉債三大法人 | Foreign/Investment_Trust/Dealer Buy/Sell, cb_id, date |
| TaiwanStockConvertibleBondDailyOverview | 可轉債每日總覽 | cb_id, ConversionPrice, IssuanceAmount, OutstandingAmount, date |
| TaiwanStockConvertibleBondMonthlyAnalysis | 可轉換公司債月份分析表 | cb_id, cb_name, cb_name_en, custody_balance, last_month_balance, change, change_percent, issued_units, custody_accounts, pledged_units, date |
| TaiwanStockConvertibleBondPutProvision | 可轉債賣回權時程（含未來場次） | date, cb_id, cb_name, PutPrice, PutYieldRate |

## Taiwan Market - Others

| Dataset | Description | Tier | Key Columns |
|---------|------------|------|-------------|
| TaiwanStockNews | 相關新聞 | Free | date, stock_id, description, link, source, title |
| TaiwanBusinessIndicator | 景氣對策信號 | Backer | date, leading, coincident, lagging, monitoring, monitoring_color |
| TaiwanInterestRate | 台灣利率：銀行定期存款、貨幣市場利率（1987-05-31~now，定期存款 2001-01-31 起；資料來源：中央銀行；月資料，date 為資料月份最後一天，次月公布，回測要用前一個月的值；data_id 為 rate_type，可省略：TimeDeposit、InterbankCall、CommercialPaperPrimary、CommercialPaperSecondary、NegotiableCDSecondary、BankersAcceptanceSecondary（最後一筆 2020-05）、TreasuryBillPrimary、TreasuryBillSecondary、BondRepoSecondary；沒有報價的月份沒有該列，國庫券不適合當連續序列） | Free | date, rate_type, institution, tenor, rate_method, annual_rate |
| TaiwanStockIndustryChain | 產業鏈 | Backer | stock_id, industry, sub_industry, date |
| TaiwanGoldSpotPrice | 台灣黃金現貨日成交資訊（2015-01-05~now；AU9901 臺銀金、AU9902 一銀金；價格單位元／台錢、成交量單位台錢，1 台錢 = 3.75 公克，2025-10-01 前成交量已換算成台錢；無成交時價格與成交量為 0；無開盤價、收盤價） | Free(w/ data_id) | date, stock_id, max, min, average_price, Trading_Volume, Trading_turnover |

## International Markets

| Dataset | Description | Tier | Key Columns |
|---------|------------|------|-------------|
| USStockInfo | 美股總覽 | Free | date, stock_id, Country, MarketCap, stock_name |
| USStockPrice | 美股股價 daily | Free | date, stock_id, Open, High, Low, Close, Adj_Close, Volume |
| USStockPriceMinute | 美股股價 minute | Backer | date, stock_id, open, high, low, close, volume |
| UKStockInfo | 英股總覽 | Free | date, stock_id, Country, stock_name |
| UKStockPrice | 英股股價 | Free | date, stock_id, Open, High, Low, Close, Adj_Close, Volume |
| EuropeStockInfo | 歐股總覽 | Free | date, stock_id, Market, stock_name |
| EuropeStockPrice | 歐股股價 | Free | date, stock_id, Open, High, Low, Close, Adj_Close, Volume |
| JapanStockInfo | 日股總覽 | Free | date, stock_id, Exchange, Sector, stock_name |
| JapanStockPrice | 日股股價 | Free | date, stock_id, Open, High, Low, Close, Adj_Close, Volume |

## Global Economic Data

| Dataset | Description | Tier | data_id values | Key Columns |
|---------|------------|------|---------------|-------------|
| TaiwanExchangeRate | 外幣匯率 | Free | USD, EUR, JPY, GBP, CNY, HKD, AUD, CAD, CHF, IDR, KRW, MYR, NZD, PHP, SEK, SGD, THB, VND, ZAR | date, currency, cash_buy, cash_sell, spot_buy, spot_sell |
| InterestRate | 央行利率 | Free | FED, BOE, RBA, PBOC, BOC, ECB, RBNZ, RBI, CBR, BCB, BOJ, SNB | country, date, interest_rate |
| GoldPrice | 黃金價格 | Free | — | Price, date |
| CrudeOilPrices | 原油價格 | Free | WTI, Brent | date, name, price |
| GovernmentBondsYield | 美國國債殖利率 | Free | "United States 1-Month" ~ "United States 30-Year" | date, name, value |
| CnnFearGreedIndex | CNN 恐懼貪婪指數 | Backer | — | date, fear_greed, fear_greed_emotion |
