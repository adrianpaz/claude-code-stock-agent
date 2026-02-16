from dataclasses import dataclass

from stock_agent.data.fetcher import StockDataFetcher


@dataclass
class FundamentalSnapshot:
    symbol: str
    company_name: str | None = None
    sector: str | None = None
    industry: str | None = None
    market_cap: float | None = None
    # Valuation
    trailing_pe: float | None = None
    forward_pe: float | None = None
    price_to_book: float | None = None
    price_to_sales: float | None = None
    ev_to_ebitda: float | None = None
    # Profitability
    roe: float | None = None
    roa: float | None = None
    profit_margin: float | None = None
    operating_margin: float | None = None
    gross_margin: float | None = None
    # Growth
    revenue_growth: float | None = None
    earnings_growth: float | None = None
    # Financial health
    debt_to_equity: float | None = None
    current_ratio: float | None = None
    quick_ratio: float | None = None
    total_debt: float | None = None
    total_cash: float | None = None
    free_cashflow: float | None = None
    # Dividends
    dividend_yield: float | None = None
    payout_ratio: float | None = None
    # Price context
    current_price: float | None = None
    fifty_two_week_high: float | None = None
    fifty_two_week_low: float | None = None
    beta: float | None = None

    def to_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items() if v is not None}


_INFO_FIELD_MAP = {
    "company_name": "longName",
    "sector": "sector",
    "industry": "industry",
    "market_cap": "marketCap",
    "trailing_pe": "trailingPE",
    "forward_pe": "forwardPE",
    "price_to_book": "priceToBook",
    "price_to_sales": "priceToSalesTrailing12Months",
    "ev_to_ebitda": "enterpriseToEbitda",
    "roe": "returnOnEquity",
    "roa": "returnOnAssets",
    "profit_margin": "profitMargins",
    "operating_margin": "operatingMargins",
    "gross_margin": "grossMargins",
    "revenue_growth": "revenueGrowth",
    "earnings_growth": "earningsGrowth",
    "debt_to_equity": "debtToEquity",
    "current_ratio": "currentRatio",
    "quick_ratio": "quickRatio",
    "total_debt": "totalDebt",
    "total_cash": "totalCash",
    "free_cashflow": "freeCashflow",
    "dividend_yield": "dividendYield",
    "payout_ratio": "payoutRatio",
    "current_price": "currentPrice",
    "fifty_two_week_high": "fiftyTwoWeekHigh",
    "fifty_two_week_low": "fiftyTwoWeekLow",
    "beta": "beta",
}


class FundamentalAnalyzer:
    def __init__(self, fetcher: StockDataFetcher):
        self.fetcher = fetcher

    def analyze(self, symbol: str) -> FundamentalSnapshot:
        info = self.fetcher.get_info(symbol)
        kwargs: dict = {"symbol": symbol}
        for attr_name, info_key in _INFO_FIELD_MAP.items():
            kwargs[attr_name] = info.get(info_key)
        return FundamentalSnapshot(**kwargs)
