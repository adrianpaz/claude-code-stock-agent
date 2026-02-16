import time
import logging

import pandas as pd
import yfinance as yf

from stock_agent.data.cache import CacheManager
from stock_agent.config.settings import (
    API_DELAY_SECONDS,
    CACHE_TTL_FINANCIALS,
    CACHE_TTL_HISTORY_DAILY,
    CACHE_TTL_INFO,
    CACHE_TTL_NEWS,
    CACHE_TTL_RECOMMENDATIONS,
)

logger = logging.getLogger(__name__)


class StockDataFetcher:
    """Centralized yfinance wrapper with transparent caching."""

    def __init__(self, cache: CacheManager | None = None):
        self.cache = cache or CacheManager()

    def get_info(self, symbol: str) -> dict:
        cache_key = f"info:{symbol}"
        cached = self.cache.get(cache_key)
        if cached is not None:
            return cached
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            self.cache.set(cache_key, info, ttl=CACHE_TTL_INFO)
            return info
        except Exception as e:
            logger.error("Failed to fetch info for %s: %s", symbol, e)
            return {"error": str(e), "symbol": symbol}

    def get_history(self, symbol: str, period: str = "6mo") -> pd.DataFrame:
        cache_key = f"history:{symbol}:{period}:1d"
        cached = self.cache.get(cache_key)
        if cached is not None:
            return cached
        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period, interval="1d")
            self.cache.set(cache_key, df, ttl=CACHE_TTL_HISTORY_DAILY)
            return df
        except Exception as e:
            logger.error("Failed to fetch history for %s: %s", symbol, e)
            return pd.DataFrame()

    def get_financials(self, symbol: str) -> dict:
        cache_key = f"financials:{symbol}"
        cached = self.cache.get(cache_key)
        if cached is not None:
            return cached
        try:
            ticker = yf.Ticker(symbol)
            result = {
                "income_stmt": ticker.income_stmt,
                "quarterly_income_stmt": ticker.quarterly_income_stmt,
                "balance_sheet": ticker.balance_sheet,
                "quarterly_balance_sheet": ticker.quarterly_balance_sheet,
                "cashflow": ticker.cashflow,
                "quarterly_cashflow": ticker.quarterly_cashflow,
            }
            self.cache.set(cache_key, result, ttl=CACHE_TTL_FINANCIALS)
            return result
        except Exception as e:
            logger.error("Failed to fetch financials for %s: %s", symbol, e)
            return {"error": str(e)}

    def get_news(self, symbol: str) -> list[dict]:
        cache_key = f"news:{symbol}"
        cached = self.cache.get(cache_key)
        if cached is not None:
            return cached
        try:
            ticker = yf.Ticker(symbol)
            news = ticker.news
            self.cache.set(cache_key, news, ttl=CACHE_TTL_NEWS)
            return news
        except Exception as e:
            logger.error("Failed to fetch news for %s: %s", symbol, e)
            return []

    def get_recommendations(self, symbol: str) -> dict:
        cache_key = f"recommendations:{symbol}"
        cached = self.cache.get(cache_key)
        if cached is not None:
            return cached
        try:
            ticker = yf.Ticker(symbol)
            result = {
                "recommendations": ticker.recommendations,
                "upgrades_downgrades": ticker.upgrades_downgrades,
            }
            self.cache.set(cache_key, result, ttl=CACHE_TTL_RECOMMENDATIONS)
            return result
        except Exception as e:
            logger.error("Failed to fetch recommendations for %s: %s", symbol, e)
            return {"error": str(e)}

    def batch_get_info(self, symbols: list[str]) -> dict[str, dict]:
        results = {}
        for symbol in symbols:
            results[symbol] = self.get_info(symbol)
            time.sleep(API_DELAY_SECONDS)
        return results
