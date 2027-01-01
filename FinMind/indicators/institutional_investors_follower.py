import typing

import numpy as np
import pandas as pd

from FinMind.schema.data import Dataset


def add_institutional_investors_follower(
    stock_price: pd.DataFrame,
    additional_dataset_obj,
    n_days: int = 10,
    **kwargs,
) -> pd.DataFrame:
    """
    url: "https://www.finlab.tw/%E8%85%A6%E5%8A%9B%E6%BF%80%E7%9B%AA%E7%9A%84%E5%A4%96%E8%B3%87%E7%AD%96%E7%95%A5%EF%BC%81/"
    summary:
        策略概念: 法人大量買超會導致股價上漲, 賣超反之
        指標數值:
             1: 三大法人買賣超, 與前 n 天相比異常偏高(大量買超)
            -1: 三大法人買賣超, 與前 n 天相比異常偏低(大量賣超)
             0: 無異常
            (異常: 與前 n 天平均的差距, 超過 3 倍標準差)
        跟隨法人: 等於 1 時買入, 等於 -1 時賣出
    """
    stock_price = stock_price.sort_values("date")
    institutional_investors_buy_sell = getattr(
        additional_dataset_obj, Dataset.TaiwanStockInstitutionalInvestorsBuySell
    )
    institutional_investors_buy_sell = institutional_investors_buy_sell.groupby(
        ["date", "stock_id"], as_index=False
    ).agg({"buy": "sum", "sell": "sum"})
    institutional_investors_buy_sell["diff"] = (
        institutional_investors_buy_sell["buy"]
        - institutional_investors_buy_sell["sell"]
    )
    stock_price = pd.merge(
        stock_price,
        institutional_investors_buy_sell[["stock_id", "date", "diff"]],
        on=["stock_id", "date"],
        how="left",
    ).fillna(0)
    stock_price["InstitutionalInvestorsFollower"] = __detect_Abnormal_Peak(
        y=stock_price["diff"].values,
        lag=n_days,
        threshold=3,
        influence=0.35,
    )
    stock_price = stock_price.drop(["diff"], axis=1)
    return stock_price


def __detect_Abnormal_Peak(
    y: np.array, lag: int, threshold: float, influence: float
) -> typing.List[float]:
    signals = np.zeros(len(y))
    filtered_y = np.array(y)
    avg_filter = [0] * len(y)
    std_filter = [0] * len(y)
    avg_filter[lag - 1] = np.mean(y[0:lag])
    std_filter[lag - 1] = np.std(y[0:lag])
    for i in range(lag, len(y)):
        if abs(y[i] - avg_filter[i - 1]) > threshold * std_filter[i - 1]:
            if y[i] > avg_filter[i - 1]:
                signals[i] = 1
            else:
                signals[i] = -1

            filtered_y[i] = (
                influence * y[i] + (1 - influence) * filtered_y[i - 1]
            )
            avg_filter[i] = np.mean(filtered_y[(i - lag + 1) : i + 1])
            std_filter[i] = np.std(filtered_y[(i - lag + 1) : i + 1])
        else:
            signals[i] = 0
            filtered_y[i] = y[i]
            avg_filter[i] = np.mean(filtered_y[(i - lag + 1) : i + 1])
            std_filter[i] = np.std(filtered_y[(i - lag + 1) : i + 1])
    return list(signals)
