"""CLI entry point for stock analysis tools."""

import argparse
import sys


def main():
    parser = argparse.ArgumentParser(
        prog="finanse",
        description="Stock Analysis — Technical and Fundamental Analysis",
    )
    subparsers = parser.add_subparsers(dest="command")

    # technical
    tech_p = subparsers.add_parser("technical", help="Technical analysis for a stock")
    tech_p.add_argument("symbol", help="Ticker symbol")
    tech_p.add_argument("--period", "-p", default="6mo",
                        choices=["1mo", "3mo", "6mo", "1y", "2y"])

    # fundamental
    fund_p = subparsers.add_parser("fundamental", help="Fundamental analysis for a stock")
    fund_p.add_argument("symbol", help="Ticker symbol")

    # info
    info_p = subparsers.add_parser("info", help="Quick stock summary")
    info_p.add_argument("symbol", help="Ticker symbol")

    # compare
    cmp_p = subparsers.add_parser("compare", help="Compare multiple stocks")
    cmp_p.add_argument("symbols", nargs="+", help="Ticker symbols")
    cmp_p.add_argument("--metrics", nargs="+", help="Specific metrics to compare")

    # markets
    subparsers.add_parser("markets", help="List available markets")

    # cache
    cache_p = subparsers.add_parser("cache", help="Cache management")
    cache_p.add_argument("action", choices=["clear", "stats"])

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    from stock_agent.cli import commands

    handler = getattr(commands, f"cmd_{args.command}", None)
    if handler:
        handler(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
