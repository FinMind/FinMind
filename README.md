<p align="center">
  <img src="https://raw.githubusercontent.com/FinMind/FinMind/master/logo.png" width="820" height="312">
</p>

<p align="center">
  <a href="https://github.com/FinMind/FinMind/actions/workflows/python-package.yml"><img src="https://github.com/FinMind/FinMind/actions/workflows/python-package.yml/badge.svg?branch=master" alt="Build Status"></a>
  <a href="https://github.com/FinMind/FinMind/blob/master/LICENSE"><img src="https://img.shields.io/github/license/FinMind/FinMind" alt="license"></a>
  <a href="https://finmind.github.io/"><img src="https://readthedocs.org/projects/finminddoc/badge/?version=latest" alt="Documentation Status"></a>
  <a href="https://gitter.im/FinMindTW/community?utm_source=badge&utm_medium=badge&utm_campaign=pr-badge"><img src="https://badges.gitter.im/FinMindTW/community.svg" alt="Gitter"></a>
  <a href="https://badge.fury.io/py/FinMind"><img src="https://badge.fury.io/py/FinMind.svg" alt="PyPI version"></a>
  <a href="https://pypi.org/project/FinMind/"><img src="https://img.shields.io/pypi/pyversions/FinMind" alt="Python Versions"></a>
  <!--<a href="https://coveralls.io/github/linsamtw/FinMind?branch=master"><img src="https://coveralls.io/repos/github/linsamtw/FinMind/badge.svg?branch=master" alt="Coverage Status"></a>-->
</p>

## Donate

* [贊助我們發展更多功能](https://finmindtrade.com/analysis/#/Sponsor/sponsor)

<a href="https://finmindtrade.com/analysis/#/Sponsor/sponsor"><img src="https://payment.ecpay.com.tw/Content/themes/WebStyle20170517/images/ecgo.png" alt=""/></a>

* [FinMind 架構獨家解析書籍推薦](https://www.tenlong.com.tw/products/9786267757802?list_name=trs-o)
<a href="https://www.tenlong.com.tw/products/9786267273739?list_name=b-r7-zh_tw"><img src="https://github.com/FinMind/FinMindBook/blob/master/DataEngineering/FinMindBook.jpg" width="200" height="250" alt=""/></a>


## Quickstart

```python
pip install FinMind
```

+ Refer to our [Official Documentation](https://finmind.github.io/quickstart/).

## LLM / AI 整合

想用 ChatGPT、Claude 等 AI 工具查詢 FinMind 的資料集和 API 用法？我們提供 llms.txt，讓 AI 快速理解 FinMind 的所有資料集、API 端點與使用方式。

只要將以下連結貼給你的 AI 助手，即可開始對話：

- [llms.txt](https://finmind.github.io/llms.txt) — 精簡版，資料集索引與 API 概覽
- [llms-full.txt](https://finmind.github.io/llms-full.txt) — 完整版，包含所有資料集的欄位名稱、SDK 方法、參數範例
- [Agent Skill 教學](https://finmind.github.io/tutor/AgentSkill/) — 讓 AI Agent（如 Claude Code）直接查詢 FinMind 資料


## 這是什麼?

**FinMind** 提供台灣與國際市場的金融開源數據，完整資料集清單請見[官方文件](https://finmind.github.io/)。
包含

* 技術面 : 台股股價 daily、即時報價（個股、指數、權證）、歷史 tick、PER、PBR、每5秒委託成交統計、加權指數、當日沖銷交易標的及成交量值。
* 基本面 : 綜合損益表、現金流量表、資產負債表、股利政策表、除權除息結果表、月營收。
* 籌碼面 : 外資持股、股權分散表、融資融券、三大法人買賣、借券成交明細。
* 消息面 : 台股相關新聞。
* 衍生性商品 : 期貨、選擇權 daily data、即時報價、交易明細，選擇權、期貨三大法人買賣，期貨各卷商每日交易、選擇權各卷商每日交易。
* 國際市場 : 美股股價 daily、minute、美國債券殖利率、貨幣發行量(美國)、黃金價格、原油價格、G8 央行利率、G8 匯率、

資料每天更新。你不需收集資料，就可進行分析。

## What is this?

**FinMind** provides open financial datasets for Taiwan and international
markets. See the [official documentation](https://finmind.github.io/) for the
current dataset list, including

Taiwan stock trade data daily, Taiwan stock trade data (5 seconds) (2019-05-29 ~
now, more than 30 million data in total), Financial Statements, Balance Sheet,
Cash Flows Statement, Month Revenue, Holding Shares Per, Institutional Investors
Buy Sell. Taiwan Futures Trade Detail, Taiwan Option Trade Detail.

US stock price daily, minute (2019-06-01 ~ now, more than 80 million data in
total), oil price, gold
price, [G7](https://zh.wikipedia.org/zh-tw/%E5%85%AB%E5%A4%A7%E5%B7%A5%E6%A5%AD%E5%9C%8B%E7%B5%84%E7%B9%94)
exchange rate, interest rate.

US Government Bonds Yield.

The datasets are automatically updated daily. You can analyze financial data
without having to collect the data by yourself.

--------------

## License

- [License Detail](https://github.com/FinMind/FinMind/blob/master/LICENSE)

- 本專案提供的所有內容均用於教育、非商業用途。資料僅供參考，使用者依本資料交易發生交易損失需自行負責，本專案不對資料內容錯誤、更新延誤或傳輸中斷負任何責任。

## 資訊來源與使用規定 / Data Source & Usage Rules

資訊來源：臺灣證券交易所「TWSE」、財團法人中華民國證券櫃檯買賣中心「TPEx」｜本資訊由芬麥數據股份有限公司處理提供

1. 使用者須遵守臺灣證券交易所『交易資訊使用管理辦法』及財團法人中華民國證券櫃檯買賣中心『櫃檯買賣有價證券交易資訊使用管理辦法』等交易資訊管理相關規定。
2. 所有資訊以臺灣證券交易所公告資料為準。

- **台股即時資料**：依臺灣證券交易所規定，使用台股即時資料（`taiwan_stock_tick_snapshot`）須於 **2027-01-31** 前在[會員中心](https://finmindtrade.com/analysis/#/account/user)填寫姓名、電話、地址。2027-01-31 前未填寫仍可使用，API 回應會附 `profile_notice` 提醒；2027-01-31 起未填寫者將無法取得台股即時資料（HTTP 403）。資料用途請見[隱私權政策](https://finmind.github.io/PrivacyPolicy/#realtime-profile)。
- **台股即時報價 snapshot**：依臺灣證券交易所規範，自 2027-02-01 起，台股即時報價 snapshot 每次請求最多 50 檔，且不再支援不帶 data_id 一次取得全部股票，請改為分批帶入 data_id（每次最多 50 檔）。
- **券商分點類資料**（台股分點、權證分點、當日卷商分點統計、鉅額交易買賣日報表）：任何方案（包含 Sponsor Pro）皆僅限用戶自行使用，不得以任何形式再傳輸或提供予第三人。
- 詳見[免責聲明與資料授權](https://finmind.github.io/Disclaimer/)。

Source: Taiwan Stock Exchange (TWSE), Taipei Exchange (TPEx) | This information is processed and provided by 芬麥數據股份有限公司 (FinMind)

1. Users must comply with the TWSE Regulations Governing the Use of Trading Information, the Taipei Exchange Rules Governing Use of Trading Information on TPEx Securities Transactions, and other applicable rules on trading information.
2. All information is subject to the data announced by the Taiwan Stock Exchange.

- **Taiwan stock real-time data**: under Taiwan Stock Exchange regulations, users of Taiwan stock real-time data (`taiwan_stock_tick_snapshot`) must fill in their name, phone number, and address in the [Member Center](https://finmindtrade.com/analysis/#/account/user) by **2027-01-31**. Before then, users who have not filled it in can still use the data, with a `profile_notice` reminder in API responses; from 2027-01-31 they will no longer be able to get Taiwan stock real-time data (HTTP 403). See the [Privacy Policy](https://finmind.github.io/en/PrivacyPolicy/#realtime-profile).
- **Taiwan stock real-time snapshot**: In accordance with Taiwan Stock Exchange (TWSE) regulations, starting 2027-02-01, the Taiwan stock real-time snapshot accepts at most 50 stocks per request, and fetching all stocks at once without data_id will no longer be supported. Please pass data_id in batches of up to 50.
- **Broker branch data** (stock and warrant broker branch trading reports, daily branch aggregate statistics, block trading daily report): for your own use only under every plan, including Sponsor Pro; must not be retransmitted or provided to third parties in any form.
- See [Disclaimer & Data Licensing](https://finmind.github.io/en/Disclaimer/).

## Project of Contents

- Dataset
    - [線上 API](http://api.finmindtrade.com/docs)
    - [Taiwan Stock Data](https://finmind.github.io/tutor/TaiwanMarket/DataList/)
    - [Document](https://finmind.github.io/)
    - [壓力測試](https://finmind.github.io/StressTest/)
  <!--- [Crawler (爬蟲)](https://github.com/FinMind/FinMind/tree/master#Crawler-爬蟲)-->
- Example
    - [backtest](/example/backtest.md)
    - [customer_dashboard_web_server](example/customer_dashboard_web_server.md)
    - [kbar_plotting.ipynb](https://colab.research.google.com/drive/1u1cJGFNCLOeBIR0PdeKlsqgKBJSvJg_y?usp=sharing)
    - [dashboard.ipynb](https://colab.research.google.com/drive/15lE2rtYuE-qoEUNNSE-cDbZiDnUFL85h?usp=sharing)

- Other
    - [Open UP Summit Slide (PPT)](https://www.slideshare.net/ssusera12be6/finmind-project-demo-199815617)
    - [Median Sharing](https://medium.com/@yanweiliu/finmind-%E4%BD%BF%E7%94%A8python%E6%9F%A5%E5%85%A8%E7%90%83%E8%82%A1%E5%83%B9-%E5%82%B5%E5%88%B8-%E5%8E%9F%E6%B2%B9%E5%83%B9%E6%A0%BC-f39d13ad6a68)
    - [HistoryUpdate](https://github.com/linsamtw/FinMind/blob/master/HistoryUpdate.md)


## Plotting

#### [kbar_plotting.ipynb](https://colab.research.google.com/drive/1u1cJGFNCLOeBIR0PdeKlsqgKBJSvJg_y?usp=sharing)

```python
# 取得股價
from FinMind.data import DataLoader

dl = DataLoader()
# 下載台股股價資料
stock_data = dl.taiwan_stock_daily(
    stock_id='2609', start_date='2018-01-01', end_date='2021-06-26'
)
# 下載三大法人資料
stock_data = dl.feature.add_kline_institutional_investors(
    stock_data
) 
# 下載融資券資料
stock_data = dl.feature.add_kline_margin_purchase_short_sale(
    stock_data
)

# 繪製k線圖
from FinMind import plotting

plotting.kline(stock_data)
```

![gif](figure/kbar_plotting.gif)

#### dashboard

![png](figure/dashboard.png)
-------------------------------------------

## Contact

<!-- Solicit partners who are interested in joint development.

徵求有興趣共同開發的夥伴。 -->

Email: FinMind.TW@gmail.com

每週日早上零點至早上七點為維護時間，不提供服務。

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for the development setup, test commands,
and pull request checklist.

## Note

+ 未來預計新增更多功能，包含個人化回測分析、chatbot 監控策略，
+ API Request 上限：300 / 小時。
+ Limit amount of request, 300 / hour.
+ 至[FinMind官網](https://finmindtrade.com/)註冊並驗證信箱後，API 的 Request 加上 `token`
  參數可以提高使用上限到 600/hr。
+ `token` 獲取方法，可在[官網](https://finmindtrade.com/analysis/#/account/login)登入後獲取。
