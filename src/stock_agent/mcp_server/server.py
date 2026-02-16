"""
MCP Server for stock-agent stock analysis.
Exposes stock analysis tools to Claude Code via stdio.
"""

import logging
import sys

from mcp.server.fastmcp import FastMCP

from stock_agent.analysis.fundamental import FundamentalAnalyzer
from stock_agent.analysis.technical import TechnicalAnalyzer
from stock_agent.config.markets import list_markets
from stock_agent.data.cache import CacheManager
from stock_agent.data.fetcher import StockDataFetcher
from stock_agent.data.news_fetcher import NewsFetcher
from stock_agent.mcp_server.formatters import (
    format_analyst_ratings,
    format_extended_news,
    format_fundamental,
    format_news,
    format_stock_info,
    format_technical,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stderr,
)
logger = logging.getLogger("stock_agent.mcp")

cache = CacheManager()
cache.cleanup_expired()
fetcher = StockDataFetcher(cache=cache)
tech_analyzer = TechnicalAnalyzer(fetcher)
fund_analyzer = FundamentalAnalyzer(fetcher)
news_fetcher = NewsFetcher(cache=cache)

mcp = FastMCP("stock-agent")


@mcp.tool()
def get_technical_analysis(symbol: str, period: str = "6mo") -> str:
    """Get detailed technical analysis for a single stock.

    Use this when the user asks about technical indicators, chart patterns,
    or trend analysis for a specific stock.

    Args:
        symbol: Ticker symbol (e.g. "AAPL", "CDR.WA", "SAP.DE").
        period: Historical period: 1mo, 3mo, 6mo, 1y, 2y. Default: 6mo.
    """
    snapshot = tech_analyzer.analyze(symbol, period=period)
    return format_technical(snapshot)


@mcp.tool()
def get_fundamental_analysis(symbol: str) -> str:
    """Get detailed fundamental analysis for a single stock.

    Use this when the user asks about valuation, financials, profitability,
    or financial health of a specific stock.

    Args:
        symbol: Ticker symbol (e.g. "AAPL", "PKO.WA", "BMW.DE").
    """
    snapshot = fund_analyzer.analyze(symbol)
    return format_fundamental(snapshot)


@mcp.tool()
def get_stock_summary(symbol: str) -> str:
    """Get a quick summary combining key technical and fundamental data.

    Use this for a general overview of a stock.

    Args:
        symbol: Ticker symbol.
    """
    tech = tech_analyzer.analyze(symbol)
    fund = fund_analyzer.analyze(symbol)
    return format_stock_info(tech, fund)


@mcp.tool()
def list_available_markets() -> str:
    """List all available stock markets and indices for scanning.

    Use this to discover which markets can be scanned.
    """
    markets = list_markets()
    lines = ["Available Markets and Indices:", ""]
    for m in markets:
        count = str(m["count"]) if not m["dynamic"] else "dynamic (loaded on first use)"
        lines.append(
            f"  {m['id']:<15s} | {m['name']:<20s} | {m['country']} | "
            f"{count} stocks | {m['description']}"
        )
    lines.append("")
    lines.append("Use market ID in compare_stocks, or pass comma-separated symbols.")
    return "\n".join(lines)


@mcp.tool()
def compare_stocks(
    symbols: list[str],
    metrics: list[str] | None = None,
) -> str:
    """Compare multiple stocks side by side on key metrics.

    Args:
        symbols: List of ticker symbols (2-10 stocks).
        metrics: Optional specific metrics to compare. Default: standard set.
    """
    if len(symbols) > 10:
        return "Please compare 10 or fewer stocks at a time."

    default_metrics = [
        "price", "rsi_14", "trend", "trailing_pe", "price_to_book",
        "roe", "profit_margin", "revenue_growth", "debt_to_equity",
        "dividend_yield", "market_cap",
    ]
    use_metrics = metrics or default_metrics

    rows: dict[str, dict] = {}
    for symbol in symbols:
        tech = tech_analyzer.analyze(symbol)
        fund = fund_analyzer.analyze(symbol)
        combined = {**tech.to_dict(), **fund.to_dict()}
        rows[symbol] = {m: combined.get(m) for m in use_metrics}

    header = f"{'Metric':<20}" + "".join(f"{s:>15}" for s in symbols)
    lines = [header, "-" * len(header)]
    for metric in use_metrics:
        row = f"{metric:<20}"
        for symbol in symbols:
            val = rows[symbol].get(metric)
            if isinstance(val, float):
                if abs(val) >= 1_000_000:
                    row += f"{val / 1_000_000_000:.1f}B".rjust(15)
                else:
                    row += f"{val:.2f}".rjust(15)
            else:
                row += f"{str(val) if val is not None else 'N/A':>15}"
        lines.append(row)

    return "\n".join(lines)


@mcp.tool()
def get_stock_news(symbol: str) -> str:
    """Get the latest news for a stock from Yahoo Finance.

    Returns ~10 most recent articles (roughly last week).
    For broader coverage (up to 30 articles, last month),
    use get_extended_news instead.

    Args:
        symbol: Ticker symbol (e.g. "AAPL", "TSLA").
    """
    news = fetcher.get_news(symbol)
    return format_news(news)


@mcp.tool()
def get_extended_news(
    symbol: str,
    timelimit: str = "m",
    max_results: int = 30,
) -> str:
    """Get extended news for a stock using DuckDuckGo News search.

    Returns more articles over a longer time period than get_stock_news.
    Works globally (no region restrictions).

    Args:
        symbol: Ticker symbol (e.g. "AAPL", "RELY", "CDR.WA").
        timelimit: Time range — "d" (day), "w" (week), "m" (month). Default: "m".
        max_results: Maximum number of articles to return (default 30).
    """
    if timelimit not in ("d", "w", "m"):
        return f"Invalid timelimit '{timelimit}'. Use 'd' (day), 'w' (week), or 'm' (month)."

    info = fetcher.get_info(symbol)
    company_name = info.get("shortName") or info.get("longName")

    results = news_fetcher.get_extended_news(
        symbol=symbol,
        company_name=company_name,
        timelimit=timelimit,
        max_results=max_results,
    )
    return format_extended_news(results, symbol, timelimit)


@mcp.tool()
def get_analyst_ratings(symbol: str) -> str:
    """Get analyst recommendations and recent upgrades/downgrades.

    Use this when the user asks about analyst opinions, price targets,
    or rating changes for a stock.

    Args:
        symbol: Ticker symbol (e.g. "AAPL", "MSFT").
    """
    recs = fetcher.get_recommendations(symbol)
    return format_analyst_ratings(recs)


def main():
    logger.info("Starting stock-agent MCP server")
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
