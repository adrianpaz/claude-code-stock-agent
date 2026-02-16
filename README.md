# stock-agent

AI-powered stock analysis system that provides technical analysis, fundamental analysis, news aggregation, sentiment scoring, and full analytical reports — all through natural language via [Claude Code](https://claude.ai/claude-code).

Built on [MCP (Model Context Protocol)](https://modelcontextprotocol.io), the system exposes 8 analysis tools and 5 specialized AI agents. Infrastructure cost: **$0** — everything runs on free, open-source technologies.

## Features

- **8 MCP tools** — technical indicators, fundamental metrics, news, analyst ratings, stock comparison, and more
- **5 AI agents** — each with its own specialization, algorithm, and output format
- **10 global markets** — USA, Poland, Germany, UK, France, Japan, Hong Kong
- **Two-tier cache** — RAM + SQLite for fast, repeated queries
- **CLI interface** — standalone command-line tool for quick lookups
- **Chart generation** — 6-panel technical analysis charts saved as PNG

## Architecture

```
Claude Code (AI + Agents)
         |
         | MCP (stdio)
         v
    MCP Server (stock-agent) — 8 tools
     /       |          \
Technical  Fundamental   News
Analyzer   Analyzer     Fetcher
     \       |          /
  StockDataFetcher   DuckDuckGo
    (yfinance)         (ddgs)
         \              /
       CacheManager (RAM + SQLite)
```

## Requirements

- Python 3.13+
- [uv](https://docs.astral.sh/uv/) — fast Python package manager
- [Claude Code](https://docs.anthropic.com/en/docs/claude-code) — for AI agent functionality

## Installation

```bash
# Clone the repository
git clone <repo-url>
cd agent-finanse

# Install dependencies
uv sync
```

That's it. `uv sync` creates a virtual environment and installs all dependencies automatically.

## Usage

### With Claude Code (recommended)

The MCP server is configured in `.mcp.json`. Once you open the project in Claude Code, the 8 tools and 5 agents are available immediately.

**Ask questions in natural language:**

```
> Analyze AAPL technically

> What's the fundamental valuation of MSFT?

> Compare AAPL, MSFT, and GOOGL

> Give me a full report on CDR.WA
```

**Use specialized agents by name:**

```
> @agent-techniczna analyze TSLA

> @agent-fundamenty evaluate PKO.WA

> @agent-news what's happening with NVDA?

> @agent-sentyment sentiment analysis for AAPL

> @agent-raport full report on KGH.WA
```

### CLI

The project also ships a standalone CLI:

```bash
# Technical analysis
uv run stock technical AAPL
uv run stock technical CDR.WA --period 1y

# Fundamental analysis
uv run stock fundamental MSFT

# Quick summary
uv run stock info TSLA

# Compare stocks
uv run stock compare AAPL MSFT GOOGL

# List available markets
uv run stock markets

# Cache management
uv run stock cache stats
uv run stock cache clear
```

### MCP Server (standalone)

Run the MCP server directly:

```bash
uv run stock-mcp
```

Or via Python module:

```bash
uv run python -m stock_agent.mcp_server.server
```

## MCP Tools

| Tool | Description |
|------|-------------|
| `get_technical_analysis` | 11 technical indicators (RSI, MACD, SMA, EMA, Bollinger, ATR, OBV) |
| `get_fundamental_analysis` | 26 fundamental metrics (P/E, P/B, ROE, margins, debt, dividends) |
| `get_stock_summary` | Quick overview combining key technical + fundamental data |
| `compare_stocks` | Side-by-side comparison of 2-10 stocks |
| `list_available_markets` | List all 10 supported markets and indices |
| `get_stock_news` | ~10 latest articles from Yahoo Finance |
| `get_extended_news` | Up to 30 articles from DuckDuckGo News |
| `get_analyst_ratings` | Analyst recommendations, target prices, upgrades/downgrades |

## AI Agents

| Agent | Role |
|-------|------|
| **agent-techniczna** | Technical analysis expert — interprets indicators, identifies patterns, generates charts |
| **agent-fundamenty** | Fundamental analysis expert — evaluates valuation, business quality, financial health |
| **agent-news** | Market news analyst — finds, classifies, and assesses impact of news |
| **agent-sentyment** | Sentiment analyst — aggregates sentiment from analysts (30%), target prices (20%), news (25%), social media (25%) into a -100 to +100 score |
| **agent-raport** | Report generator — orchestrates all analyses into a full 7-section report with 1-10 scoring |

## Supported Markets

| Market | Country | Stocks |
|--------|---------|--------|
| Dow Jones 30 | USA | 30 |
| S&P 500 | USA | ~500 (dynamic) |
| NASDAQ 100 | USA | ~100 (dynamic) |
| WIG20 | Poland | 20 |
| mWIG40 | Poland | 40 |
| WIG (all) | Poland | ~400 (dynamic) |
| DAX 40 | Germany | 38 |
| FTSE 100 | UK | 100 (dynamic) |
| CAC 40 | France | 40 |
| Nikkei 225 | Japan | 225 (dynamic) |
| Hang Seng | Hong Kong | ~50 (dynamic) |

Any valid Yahoo Finance ticker works regardless of market (e.g. `RELY`, `SAP.DE`, `7203.T`).

## Caching

Two-tier cache minimizes API calls:

| Data type | TTL |
|-----------|-----|
| Company info | 1 hour |
| Price history | 1 hour |
| Fundamentals | 24 hours |
| Recommendations | 12 hours |
| News | 30 minutes |
| Index composition | 7 days |

Cache persists across restarts (SQLite on disk).

## Project Structure

```
agent-finanse/
├── .claude/agents/          # AI agent definitions (Markdown)
│   ├── agent-techniczna.md
│   ├── agent-fundamenty.md
│   ├── agent-sentyment.md
│   ├── agent-news.md
│   └── agent-raport.md
├── .mcp.json                # MCP server configuration
├── src/stock_agent/
│   ├── analysis/
│   │   ├── technical.py     # Technical analysis engine
│   │   ├── fundamental.py   # Fundamental analysis engine
│   │   ├── indicators.py    # RSI, MACD, Bollinger, ATR, OBV calculations
│   │   └── chart.py         # 6-panel chart generator (matplotlib)
│   ├── cli/
│   │   ├── main.py          # CLI entry point
│   │   ├── commands.py      # CLI command handlers
│   │   └── output.py        # Terminal output formatting
│   ├── config/
│   │   ├── settings.py      # Cache TTLs, API config, indicator params
│   │   └── markets.py       # Market/index definitions + dynamic loaders
│   ├── data/
│   │   ├── fetcher.py       # Stock data fetcher (yfinance)
│   │   ├── news_fetcher.py  # Extended news fetcher (DuckDuckGo)
│   │   └── cache.py         # Two-tier cache manager (RAM + SQLite)
│   └── mcp_server/
│       ├── server.py        # MCP server (FastMCP) — 8 tools
│       └── formatters.py    # Output formatting for LLM consumption
├── tests/
├── pyproject.toml
└── README.md
```

## Development

```bash
# Run tests
uv run pytest

# Run a single test
uv run pytest tests/test_news_fetcher.py -v
```

## Tech Stack

| Component | Technology |
|-----------|-----------|
| AI | Claude Code |
| Protocol | MCP (FastMCP) |
| Language | Python 3.13 |
| Stock data | yfinance |
| News | DuckDuckGo (ddgs) |
| Charts | matplotlib |
| Cache | SQLite + in-memory |
| Package manager | uv |

## Disclaimer

This project is for **educational purposes only**. It does not constitute investment advice. The tools provide data and analysis to support your own research — investment decisions are yours to make.
