import sys
import io
import typing

import pandas as pd
import requests
from loguru import logger

from FinMind.schema.data import Dataset
from FinMind.utility.request import (
    async_request_get,
    download_storage_object,
    request_get,
)

logger.remove()
logger.add(sys.stderr, level="INFO")

# 台股即時資料用戶資料（姓名、電話、地址）提醒，同一個 process 只印一次，
# 避免輪詢 taiwan_stock_tick_snapshot 時洗版
_realtime_profile_notice_logged = False


class RealtimeProfileRequiredError(Exception):
    """未於會員中心填寫姓名、電話、地址，無法使用台股即時資料（HTTP 403）"""


class FinMindApi:
    def __init__(self, token: str = ""):
        self.__user_id = ""
        self.__password = ""
        self.__api_token = token
        self.__api_url = "https://api.finmindtrade.com/api"
        self.__api_version = "v4"
        self.__device = "package"
        self.__valid_versions = ["v3", "v4"]
        self.__session = requests.Session()
        if self.__api_token:
            self.__session.headers.update(
                {
                    "Authorization": f"Bearer {self.__api_token}",
                }
            )

    @property
    def api_usage(
        self,
        timeout: int = 5,
    ) -> int:
        url = "https://api.web.finmindtrade.com/v2/user_info"
        response = request_get(
            self.__session,
            url,
            timeout=timeout,
        ).json()
        return response.get("user_count", 0)

    @property
    def api_usage_limit(
        self,
        timeout: int = 5,
    ) -> int:
        url = "https://api.web.finmindtrade.com/v2/user_info"
        response = request_get(
            self.__session,
            url,
            timeout=timeout,
        ).json()
        return response.get("api_request_limit", 0)

    @property
    def api_version(self):
        return self.__api_version

    @api_version.setter
    def api_version(self, version: str):
        if version not in self.__valid_versions:
            logger.error(
                f"Invalid version name:{version}, The supported version is set to{' '.join(self.__valid_versions)}"
            )
            return
        self.__api_version = version

    def login_by_token(self, api_token: str):
        """
        :param api_token: finmind api token
        """
        self.__api_token = api_token
        self.__session.headers.update(
            {
                "Authorization": f"Bearer {self.__api_token}",
            }
        )
        url = "https://api.web.finmindtrade.com/v2/user_info"
        resp = self.__session.get(url)
        if resp.status_code == 200:
            logger.info("Login success")
            return True
        else:
            raise Exception(str(resp))

    def _compatible_api_version(self, params):
        if self.__api_version == "v3":
            if "start_date" in params:
                params["date"] = params.pop("start_date")
            if "data_id" in params:
                params["stock_id"] = params.pop("data_id")
        elif self.__api_version == "v4":
            if "date" in params:
                params["start_date"] = params.pop("date")
        return params

    def _compatible_endpoints_param(self, params: str) -> dict:
        if params["dataset"] in (
            "TaiwanStockTradingDailyReport",
            "TaiwanStockWarrantTradingDailyReport",
        ):
            if "start_date" in params:
                params["date"] = params.pop("start_date")
        return params

    def _extract_data(self, response_json: dict) -> list:
        if "data" not in response_json:
            msg = (
                response_json.get("msg")
                or response_json.get("detail")
                or response_json
            )
            raise Exception(f"FinMind API unexpected response: {msg}")
        return response_json["data"]

    def _dispatcher_url(self, dataset: str) -> str:
        base_url = f"{self.__api_url}/{self.__api_version}"
        url_mapping = {
            "TaiwanStockTradingDailyReportSecIdAgg": f"{base_url}/taiwan_stock_trading_daily_report_secid_agg",
            "TaiwanStockTradingDailyReport": f"{base_url}/taiwan_stock_trading_daily_report",
            "TaiwanStockWarrantTradingDailyReport": f"{base_url}/taiwan_stock_warrant_trading_daily_report",
        }
        return url_mapping.get(dataset, f"{base_url}/data")

    def get_data(
        self,
        dataset: Dataset,
        data_id: str = "",
        securities_trader_id: str = "",
        stock_id: str = "",
        start_date: str = "",
        data_id_list: typing.List[str] = None,
        securities_trader_id_list: typing.List[str] = None,
        end_date: str = "",
        timeout: int = 60,
        use_async: bool = False,
        max_retry_times: int = 30,
        extra_params: typing.Optional[typing.Dict[str, str]] = None,
    ) -> pd.DataFrame:
        """
        :param params: finmind api參數
        :param extra_params: 額外送給 API 的參數 (e.g. {"period": "15min"})
        :return:
        """
        # 只要傳入 id 列表就走非同步批次下載，不再依賴 use_async 旗標。
        # 過去 use_async 預設 False 時 sync 分支會忽略 data_id_list、
        # 只用空的 data_id 查詢，導致回傳空 DataFrame。
        # 批次路徑也要帶上另一個篩選條件與 timeout，與單一 id 路徑一致；
        # timeout 為 None 時沿用批次函式預設值。
        timeout_kwargs = {} if timeout is None else {"timeout": timeout}
        if securities_trader_id_list:
            return self._get_data_with_async_with_securities_trader_id(
                dataset=dataset,
                securities_trader_id_list=securities_trader_id_list,
                data_id=data_id,
                start_date=start_date,
                end_date=end_date,
                extra_params=extra_params,
                **timeout_kwargs,
            )
        elif data_id_list:
            return self._get_data_with_async(
                dataset=dataset,
                data_id_list=data_id_list,
                securities_trader_id=securities_trader_id,
                start_date=start_date,
                end_date=end_date,
                max_retry_times=max_retry_times,
                extra_params=extra_params,
                **timeout_kwargs,
            )
        else:
            logger.info(f"download {dataset}, data_id: {data_id}")
            params = dict(
                dataset=dataset,
                data_id=data_id,
                securities_trader_id=securities_trader_id,
                stock_id=stock_id,
                start_date=start_date,
                end_date=end_date,
                user_id=self.__user_id,
                password=self.__password,
                device=self.__device,
            )
            if extra_params:
                params.update(extra_params)
            params = self._compatible_api_version(params)
            params = self._compatible_endpoints_param(params)
            url = self._dispatcher_url(dataset)
            logger.debug(params)
            response = request_get(
                self.__session,
                url,
                params=params,
                timeout=timeout,
            ).json()
            return pd.DataFrame(self._extract_data(response))

    def _get_data_with_async(
        self,
        dataset: Dataset,
        data_id_list: typing.List[str] = None,
        start_date: str = "",
        end_date: str = "",
        timeout: int = 60,
        max_retry_times: int = 10,
        extra_params: typing.Optional[typing.Dict[str, str]] = None,
        securities_trader_id: str = "",
    ) -> pd.DataFrame:
        """
        :param params: finmind api參數
        :param extra_params: 額外送給 API 的參數 (e.g. {"period": "15min"})
        :param securities_trader_id: 有值時每個 request 都帶上券商分點篩選
        :return:
        """
        logger.info(f"download {dataset}, data_id: {data_id_list}")
        params_list = [
            self._compatible_endpoints_param(
                self._compatible_api_version(
                    params={
                        **dict(
                            dataset=dataset,
                            data_id=data_id,
                            start_date=start_date,
                            end_date=end_date,
                            user_id=self.__user_id,
                            password=self.__password,
                            device=self.__device,
                        ),
                        **(
                            {"securities_trader_id": securities_trader_id}
                            if securities_trader_id
                            else {}
                        ),
                        **(extra_params or {}),
                    }
                )
            )
            for data_id in data_id_list
        ]
        url = self._dispatcher_url(dataset)
        resp_list = async_request_get(
            self.__session,
            url,
            params_list=params_list,
            timeout=timeout,
            max_retry_times=max_retry_times,
        )
        data_list = []
        [
            data_list.extend(self._extract_data(resp.json()))
            for resp in resp_list
            if resp
        ]
        df = pd.DataFrame(data_list)
        return df

    def _get_data_with_async_with_securities_trader_id(
        self,
        dataset: Dataset,
        securities_trader_id_list: typing.List[str] = None,
        start_date: str = "",
        end_date: str = "",
        timeout: int = None,
        extra_params: typing.Optional[typing.Dict[str, str]] = None,
        data_id: str = "",
    ) -> pd.DataFrame:
        """
        :param params: finmind api參數
        :param extra_params: 額外送給 API 的參數, 與 get_data 單一 id 時相同
        :param data_id: 有值時每個 request 都帶上股票代號篩選
        :return:
        """
        logger.info(
            f"download {dataset}, securities_trader_id_list: {securities_trader_id_list}"
        )
        params_list = [
            self._compatible_endpoints_param(
                self._compatible_api_version(
                    params={
                        **dict(
                            dataset=dataset,
                            securities_trader_id=securities_trader_id,
                            start_date=start_date,
                            end_date=end_date,
                            user_id=self.__user_id,
                            password=self.__password,
                            device=self.__device,
                        ),
                        **({"data_id": data_id} if data_id else {}),
                        **(extra_params or {}),
                    }
                )
            )
            for securities_trader_id in securities_trader_id_list
        ]
        url = self._dispatcher_url(dataset)
        resp_list = async_request_get(
            self.__session,
            url,
            params_list=params_list,
            timeout=timeout,
        )
        data_list = []
        [
            data_list.extend(self._extract_data(resp.json()))
            for resp in resp_list
            if resp
        ]
        df = pd.DataFrame(data_list)
        return df

    def get_taiwan_stock_tick_snapshot(
        self,
        dataset: Dataset,
        data_id: typing.Union[str, typing.List[str]] = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """
        :param params: finmind api參數
        :return:
        """
        params = dict(
            dataset=dataset,
            data_id=data_id,
            user_id=self.__user_id,
            password=self.__password,
            device=self.__device,
        )
        params = self._compatible_api_version(params)
        url = (
            f"{self.__api_url}/{self.__api_version}/taiwan_stock_tick_snapshot"
        )
        logger.debug(params)
        resp = request_get(
            self.__session,
            url,
            params=params,
            timeout=timeout,
        )
        response = resp.json()
        self._check_realtime_profile(resp.status_code, response)
        return pd.DataFrame(self._extract_data(response))

    @staticmethod
    def _check_realtime_profile(status_code: int, response_json: dict):
        """
        依臺灣證券交易所規定，使用台股即時資料須於會員中心填寫姓名、電話、地址。
        未填寫者在期限前回應會多 profile_notice（提醒一次），期限後回 403。
        """
        global _realtime_profile_notice_logged
        if not isinstance(response_json, dict):
            return
        msg = response_json.get("msg") or ""
        if status_code == 403 and "姓名、電話、地址" in msg:
            raise RealtimeProfileRequiredError(msg)
        profile_notice = response_json.get("profile_notice")
        if profile_notice and not _realtime_profile_notice_logged:
            logger.warning(profile_notice)
            _realtime_profile_notice_logged = True

    def get_taiwan_futures_snapshot(
        self,
        dataset: Dataset,
        data_id: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """
        :param params: finmind api參數
        :return:
        """
        params = dict(
            dataset=dataset,
            data_id=data_id,
            user_id=self.__user_id,
            password=self.__password,
            device=self.__device,
        )
        params = self._compatible_api_version(params)
        url = f"{self.__api_url}/{self.__api_version}/taiwan_futures_snapshot"
        logger.debug(params)
        response = request_get(
            self.__session,
            url,
            params=params,
            timeout=timeout,
        ).json()
        return pd.DataFrame(self._extract_data(response))

    def get_taiwan_options_snapshot(
        self,
        dataset: Dataset,
        data_id: str = "",
        timeout: int = None,
    ) -> pd.DataFrame:
        """
        :param params: finmind api參數
        :return:
        """
        params = dict(
            dataset=dataset,
            data_id=data_id,
            user_id=self.__user_id,
            password=self.__password,
            device=self.__device,
        )
        params = self._compatible_api_version(params)
        url = f"{self.__api_url}/{self.__api_version}/taiwan_options_snapshot"
        logger.debug(params)
        response = request_get(
            self.__session,
            url,
            params=params,
            timeout=timeout,
        ).json()
        return pd.DataFrame(self._extract_data(response))

    def get_datalist(self, dataset: str, timeout: int = None) -> pd.DataFrame:
        params = {
            "dataset": dataset,
            "device": self.__device,
        }
        url = f"{self.__api_url}/{self.__api_version}/datalist"
        data = request_get(
            self.__session,
            url,
            params=params,
            timeout=timeout,
        ).json()
        data = self._extract_data(data)
        return data

    def translation(self, dataset: str, timeout: int = None) -> pd.DataFrame:
        # 測試v4不支援
        params = {
            "dataset": dataset,
            "device": self.__device,
        }
        url = f"{self.__api_url}/{self.__api_version}/translation"
        data = request_get(
            self.__session,
            url,
            params=params,
            timeout=timeout,
        ).json()
        data = pd.DataFrame(self._extract_data(data))
        return data

    def get_object(
        self,
        dataset: str,
        date: str,
        timeout: int,
        max_retry_times: int = 10,
    ) -> pd.DataFrame:
        """透過 signed URL 下載整日資料物件 (parquet 格式)
        傳輸中斷時會自動重試，並以 HTTP Range 從中斷處續傳
        :param dataset (str): 資料集名稱 (e.g. "TaiwanStockPriceTick")
        :param date (str): 資料日期 ("2025-01-06")
        :param timeout (int): request timeout 秒數
        :param max_retry_times (int): 最多重試次數

        :return: 該日期所有資料
        :rtype: pd.DataFrame
        """
        params = {
            "dataset": dataset,
            "date": date,
        }
        content = self.get_storage_object_content(
            params=params,
            timeout=timeout,
            max_retry_times=max_retry_times,
        )
        return pd.read_parquet(io.BytesIO(content))

    def get_storage_object_content(
        self,
        params: typing.Dict[str, typing.Union[int, str]],
        timeout: int = None,
        max_retry_times: int = 10,
    ) -> bytes:
        """呼叫 storage_objects 並跟隨 307 轉址下載檔案，回傳原始 bytes
        傳輸中斷時會自動重試，並以 HTTP Range 從中斷處續傳
        :param params (dict): storage_objects 查詢參數，需含 dataset，
            其餘依資料集而定 (e.g. date，或 data_id / year / quarter)
        :param timeout (int): request timeout 秒數
        :param max_retry_times (int): 最多重試次數

        :return: 檔案內容
        :rtype: bytes
        """
        url = f"{self.__api_url}/{self.__api_version}/storage_objects"
        return download_storage_object(
            self.__session,
            url,
            params=params,
            timeout=timeout,
            max_retry_times=max_retry_times,
        )
