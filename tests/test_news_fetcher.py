"""Tests for NewsFetcher (extended news via DuckDuckGo)."""

from unittest.mock import MagicMock, patch

from stock_agent.data.cache import CacheManager
from stock_agent.data.news_fetcher import NewsFetcher


def _make_cache():
    return CacheManager(use_disk=False)


def _sample_ddgs_results():
    return [
        {
            "title": "Older article",
            "body": "Body of older article",
            "url": "https://example.com/old",
            "source": "Reuters",
            "date": "2025-01-10T12:00:00+00:00",
        },
        {
            "title": "Newer article",
            "body": "Body of newer article",
            "url": "https://example.com/new",
            "source": "Bloomberg",
            "date": "2025-01-20T08:00:00+00:00",
        },
    ]


class TestBuildQuery:
    def test_with_company_name(self):
        nf = NewsFetcher(cache=_make_cache())
        assert nf._build_query("RELY", "Remitly Global") == "RELY Remitly Global stock"

    def test_without_company_name(self):
        nf = NewsFetcher(cache=_make_cache())
        assert nf._build_query("RELY", None) == "RELY stock"


class TestNormalizeResults:
    def test_sorts_by_date_descending(self):
        nf = NewsFetcher(cache=_make_cache())
        raw = _sample_ddgs_results()
        result = nf._normalize_results(raw, "AAPL")
        assert result[0]["date"] > result[1]["date"]

    def test_adds_symbol_and_provider(self):
        nf = NewsFetcher(cache=_make_cache())
        raw = _sample_ddgs_results()[:1]
        result = nf._normalize_results(raw, "TSLA")
        assert result[0]["symbol"] == "TSLA"
        assert result[0]["provider"] == "DuckDuckGo News"


class TestGetExtendedNews:
    @patch("stock_agent.data.news_fetcher.DDGS")
    def test_returns_normalized_results(self, mock_ddgs_cls):
        mock_instance = MagicMock()
        mock_instance.news.return_value = _sample_ddgs_results()
        mock_ddgs_cls.return_value = mock_instance

        nf = NewsFetcher(cache=_make_cache())
        results = nf.get_extended_news("AAPL", company_name="Apple Inc")
        assert len(results) == 2
        assert results[0]["title"] == "Newer article"
        assert results[1]["title"] == "Older article"
        mock_instance.news.assert_called_once()

    @patch("stock_agent.data.news_fetcher.DDGS")
    def test_caches_results(self, mock_ddgs_cls):
        mock_instance = MagicMock()
        mock_instance.news.return_value = _sample_ddgs_results()
        mock_ddgs_cls.return_value = mock_instance

        cache = _make_cache()
        nf = NewsFetcher(cache=cache)
        nf.get_extended_news("AAPL", timelimit="w", max_results=10)
        nf.get_extended_news("AAPL", timelimit="w", max_results=10)
        # DDGS should only be called once — second call hits cache
        assert mock_ddgs_cls.call_count == 1

    @patch("stock_agent.data.news_fetcher.DDGS")
    def test_different_timelimits_use_separate_cache(self, mock_ddgs_cls):
        mock_instance = MagicMock()
        mock_instance.news.return_value = _sample_ddgs_results()
        mock_ddgs_cls.return_value = mock_instance

        cache = _make_cache()
        nf = NewsFetcher(cache=cache)
        nf.get_extended_news("AAPL", timelimit="d", max_results=10)
        nf.get_extended_news("AAPL", timelimit="w", max_results=10)
        assert mock_ddgs_cls.call_count == 2

    @patch("stock_agent.data.news_fetcher.DDGS")
    def test_returns_empty_on_exception(self, mock_ddgs_cls):
        mock_instance = MagicMock()
        mock_instance.news.side_effect = Exception("Network error")
        mock_ddgs_cls.return_value = mock_instance

        nf = NewsFetcher(cache=_make_cache())
        results = nf.get_extended_news("AAPL")
        assert results == []
