"""CLI command handlers."""

from stock_agent.analysis.fundamental import FundamentalAnalyzer
from stock_agent.analysis.technical import TechnicalAnalyzer
from stock_agent.cli.output import (
    print_fundamental,
    print_technical,
    format_number,
    print_table,
)
from stock_agent.config.markets import list_markets
from stock_agent.data.cache import CacheManager
from stock_agent.data.fetcher import StockDataFetcher


def _build_components():
    cache = CacheManager()
    cache.cleanup_expired()
    fetcher = StockDataFetcher(cache=cache)
    ta = TechnicalAnalyzer(fetcher)
    fa = FundamentalAnalyzer(fetcher)
    return cache, fetcher, ta, fa


def cmd_technical(args):
    _, fetcher, ta, _ = _build_components()
    snapshot = ta.analyze(args.symbol, period=args.period)
    print_technical(snapshot)


def cmd_fundamental(args):
    _, fetcher, _, fa = _build_components()
    snapshot = fa.analyze(args.symbol)
    print_fundamental(snapshot)


def cmd_info(args):
    _, fetcher, ta, fa = _build_components()
    tech = ta.analyze(args.symbol)
    fund = fa.analyze(args.symbol)

    name = fund.company_name or args.symbol
    print(f"\n{'='*50}")
    print(f"{name} ({args.symbol})")
    print(f"{'='*50}")
    print(f"Price: {tech.price}  |  Trend: {tech.trend}")
    print(f"RSI: {format_number(tech.rsi_14)}  |  P/E: {format_number(fund.trailing_pe)}")
    print(f"Sector: {fund.sector or 'N/A'}  |  Market Cap: {format_number(fund.market_cap)}")
    if tech.macd:
        print(f"MACD Histogram: {tech.macd['histogram']}")
    print(f"52w Range: {format_number(fund.fifty_two_week_low)} - {format_number(fund.fifty_two_week_high)}")
    dv = fund.dividend_yield
    print(f"Dividend Yield: {format_number(dv * 100 if dv else None)}%")


def cmd_compare(args):
    _, fetcher, ta, fa = _build_components()
    symbols = args.symbols

    default_metrics = [
        "price", "rsi_14", "trend", "trailing_pe", "price_to_book",
        "roe", "profit_margin", "revenue_growth", "debt_to_equity",
        "dividend_yield", "market_cap",
    ]
    metrics = args.metrics or default_metrics

    rows_data: dict[str, dict] = {}
    for symbol in symbols:
        tech = ta.analyze(symbol)
        fund = fa.analyze(symbol)
        combined = {**tech.to_dict(), **fund.to_dict()}
        rows_data[symbol] = {m: combined.get(m) for m in metrics}

    headers = ["Metric"] + symbols
    rows = []
    for metric in metrics:
        row = [metric]
        for symbol in symbols:
            val = rows_data[symbol].get(metric)
            row.append(format_number(val))
        rows.append(row)

    print(f"\nComparison: {', '.join(symbols)}\n")
    print_table(headers, rows)


def cmd_markets(args):
    markets = list_markets()
    print("\nAvailable Markets and Indices:\n")
    headers = ["ID", "Name", "Country", "Stocks", "Dynamic", "Description"]
    rows = []
    for m in markets:
        rows.append([
            m["id"],
            m["name"],
            m["country"],
            str(m["count"]) if not m["dynamic"] else "dynamic",
            "yes" if m["dynamic"] else "",
            m["description"],
        ])
    print_table(headers, rows)
    print("\nUse market ID with --market flag, or pass comma-separated symbols.")


def cmd_cache(args):
    cache = CacheManager()
    if args.action == "clear":
        cache.clear()
        print("Cache cleared.")
    elif args.action == "stats":
        stats = cache.stats()
        print(f"Memory entries: {stats['memory_entries']}")
        print(f"Disk entries: {stats['disk_entries']}")
