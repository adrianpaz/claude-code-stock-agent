"""Extended news fetcher using DuckDuckGo Search (ddgs)."""

import logging

from ddgs import DDGS

from stock_agent.config.settings import (
    CACHE_TTL_EXTENDED_NEWS,
    NEWS_DEFAULT_REGION,
    NEWS_DEFAULT_TIMELIMIT,
    NEWS_MAX_RESULTS,
    NEWS_SEARCH_TIMEOUT,
)
from stock_agent.data.cache import CacheManager

logger = logging.getLogger(__name__)


class NewsFetcher:
    """Fetches extended news via DuckDuckGo Search with caching."""

    def __init__(self, cache: CacheManager):
        self.cache = cache

    def get_extended_news(
        self,
        symbol: str,
        company_name: str | None = None,
        timelimit: str = NEWS_DEFAULT_TIMELIMIT,
        max_results: int = NEWS_MAX_RESULTS,
    ) -> list[dict]:
        cache_key = f"extended_news:{symbol}:{timelimit}:{max_results}"
        cached = self.cache.get(cache_key)
        if cached is not None:
            return cached

        query = self._build_query(symbol, company_name)
        try:
            raw_results = DDGS(timeout=NEWS_SEARCH_TIMEOUT).news(
                keywords=query,
                region=NEWS_DEFAULT_REGION,
                timelimit=timelimit,
                max_results=max_results,
            )
            results = self._normalize_results(raw_results, symbol)
            self.cache.set(cache_key, results, ttl=CACHE_TTL_EXTENDED_NEWS)
            return results
        except Exception as e:
            logger.error("Failed to fetch extended news for %s: %s", symbol, e)
            return []

    def _build_query(self, symbol: str, company_name: str | None) -> str:
        if company_name:
            return f"{symbol} {company_name} stock"
        return f"{symbol} stock"

    def _normalize_results(self, raw_results: list[dict], symbol: str) -> list[dict]:
        normalized = []
        for item in raw_results:
            normalized.append({
                "title": item.get("title", ""),
                "body": item.get("body", ""),
                "url": item.get("url", ""),
                "source": item.get("source", ""),
                "date": item.get("date", ""),
                "symbol": symbol,
                "provider": "DuckDuckGo News",
            })
        normalized.sort(key=lambda x: x["date"], reverse=True)
        return normalized
