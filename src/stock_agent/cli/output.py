"""Terminal output formatting."""


def format_number(val, decimals: int = 2) -> str:
    if val is None:
        return "N/A"
    if isinstance(val, float):
        if abs(val) >= 1_000_000_000:
            return f"{val / 1_000_000_000:.1f}B"
        if abs(val) >= 1_000_000:
            return f"{val / 1_000_000:.1f}M"
        return f"{val:.{decimals}f}"
    return str(val)


def print_table(headers: list[str], rows: list[list[str]], col_widths: list[int] | None = None):
    if not col_widths:
        col_widths = [max(len(h), max((len(str(r[i])) for r in rows), default=0)) + 2
                      for i, h in enumerate(headers)]

    header_line = "".join(h.ljust(w) for h, w in zip(headers, col_widths))
    print(header_line)
    print("-" * len(header_line))
    for row in rows:
        print("".join(str(v).ljust(w) for v, w in zip(row, col_widths)))


def print_technical(snapshot):
    d = snapshot.to_dict()
    print(f"\n{'='*50}")
    print(f"Technical Analysis: {snapshot.symbol}")
    print(f"{'='*50}")
    print(f"Price: {snapshot.price}")
    print(f"Trend: {snapshot.trend}")
    print()
    print("Moving Averages:")
    for name in ("sma_20", "sma_50", "sma_200", "ema_12", "ema_26"):
        print(f"  {name.upper()}: {format_number(d.get(name))}")
    print()
    print("Oscillators:")
    print(f"  RSI (14): {format_number(d.get('rsi_14'))}")
    if snapshot.macd:
        print(f"  MACD:      {snapshot.macd['macd']}")
        print(f"  Signal:    {snapshot.macd['signal']}")
        print(f"  Histogram: {snapshot.macd['histogram']}")
    print()
    if snapshot.bollinger:
        print("Bollinger Bands (20, 2):")
        print(f"  Upper:  {snapshot.bollinger['upper']}")
        print(f"  Middle: {snapshot.bollinger['middle']}")
        print(f"  Lower:  {snapshot.bollinger['lower']}")
        print()
    print("Volume:")
    print(f"  Avg (20d): {format_number(d.get('volume_avg_20'), 0)}")
    print(f"  Ratio:     {format_number(d.get('volume_ratio'))}")
    print(f"\nATR (14): {format_number(d.get('atr_14'))}")
    if snapshot.candlestick_patterns:
        print(f"Patterns: {', '.join(snapshot.candlestick_patterns)}")


def print_fundamental(snapshot):
    d = snapshot.to_dict()
    print(f"\n{'='*50}")
    print(f"Fundamental Analysis: {snapshot.symbol}")
    if snapshot.company_name:
        print(f"{snapshot.company_name}")
    print(f"{'='*50}")
    if snapshot.sector:
        print(f"Sector: {snapshot.sector} | Industry: {snapshot.industry or 'N/A'}")
    print(f"Market Cap: {format_number(d.get('market_cap'))}")
    print()
    print("Valuation:")
    for k in ("trailing_pe", "forward_pe", "price_to_book", "price_to_sales", "ev_to_ebitda"):
        print(f"  {k}: {format_number(d.get(k))}")
    print()
    print("Profitability:")
    for k in ("roe", "roa", "profit_margin", "operating_margin", "gross_margin"):
        val = d.get(k)
        print(f"  {k}: {format_number(val * 100 if val else None)}%")
    print()
    print("Growth:")
    for k in ("revenue_growth", "earnings_growth"):
        val = d.get(k)
        print(f"  {k}: {format_number(val * 100 if val else None)}%")
    print()
    print("Financial Health:")
    for k in ("debt_to_equity", "current_ratio", "quick_ratio"):
        print(f"  {k}: {format_number(d.get(k))}")
    print(f"  Total Debt: {format_number(d.get('total_debt'))}")
    print(f"  Total Cash: {format_number(d.get('total_cash'))}")
    print(f"  Free Cash Flow: {format_number(d.get('free_cashflow'))}")
    print()
    print("Dividends:")
    dv = d.get("dividend_yield")
    print(f"  Yield: {format_number(dv * 100 if dv else None)}%")
    pr = d.get("payout_ratio")
    print(f"  Payout Ratio: {format_number(pr * 100 if pr else None)}%")
    print()
    print("Price Context:")
    print(f"  Current: {format_number(d.get('current_price'))}")
    print(f"  52w High: {format_number(d.get('fifty_two_week_high'))}")
    print(f"  52w Low:  {format_number(d.get('fifty_two_week_low'))}")
    print(f"  Beta: {format_number(d.get('beta'))}")
