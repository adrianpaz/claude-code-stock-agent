"""Format data for LLM consumption (Claude reads MCP tool results)."""


def _fmt(val, decimals: int = 2) -> str:
    if val is None:
        return "N/A"
    if isinstance(val, float):
        if abs(val) >= 1_000_000_000:
            return f"{val / 1_000_000_000:.1f}B"
        if abs(val) >= 1_000_000:
            return f"{val / 1_000_000:.1f}M"
        return f"{val:.{decimals}f}"
    return str(val)


def _pct(val) -> str:
    if val is None:
        return "N/A"
    return f"{val * 100:.1f}%"


def format_technical(snapshot) -> str:
    d = snapshot.to_dict()
    lines = [
        f"Technical Analysis: {snapshot.symbol}",
        f"{'=' * 50}",
        f"Price: {snapshot.price}",
        f"Trend: {snapshot.trend}",
        "",
        "Moving Averages:",
        f"  SMA 20:  {_fmt(d.get('sma_20'))}",
        f"  SMA 50:  {_fmt(d.get('sma_50'))}",
        f"  SMA 200: {_fmt(d.get('sma_200'))}",
        f"  EMA 12:  {_fmt(d.get('ema_12'))}",
        f"  EMA 26:  {_fmt(d.get('ema_26'))}",
        "",
        "Oscillators:",
        f"  RSI (14): {_fmt(d.get('rsi_14'))}",
    ]
    if snapshot.macd:
        lines.extend([
            f"  MACD:      {snapshot.macd['macd']}",
            f"  Signal:    {snapshot.macd['signal']}",
            f"  Histogram: {snapshot.macd['histogram']}",
        ])
    if snapshot.bollinger:
        lines.extend([
            "",
            "Bollinger Bands (20, 2):",
            f"  Upper:  {snapshot.bollinger['upper']}",
            f"  Middle: {snapshot.bollinger['middle']}",
            f"  Lower:  {snapshot.bollinger['lower']}",
        ])
    lines.extend([
        "",
        "Volume:",
        f"  Avg (20d): {_fmt(d.get('volume_avg_20'), 0)}",
        f"  Ratio (current/avg): {_fmt(d.get('volume_ratio'))}",
        f"",
        f"ATR (14): {_fmt(d.get('atr_14'))}",
    ])
    if snapshot.candlestick_patterns:
        lines.append(f"Candlestick Patterns: {', '.join(snapshot.candlestick_patterns)}")
    return "\n".join(lines)


def format_fundamental(snapshot) -> str:
    d = snapshot.to_dict()
    lines = [
        f"Fundamental Analysis: {snapshot.symbol}",
        f"{snapshot.company_name or ''}",
        f"{'=' * 50}",
        f"Sector: {snapshot.sector or 'N/A'} | Industry: {snapshot.industry or 'N/A'}",
        f"Market Cap: {_fmt(d.get('market_cap'))}",
        "",
        "Valuation:",
        f"  Trailing P/E: {_fmt(d.get('trailing_pe'))}",
        f"  Forward P/E:  {_fmt(d.get('forward_pe'))}",
        f"  P/B:          {_fmt(d.get('price_to_book'))}",
        f"  P/S:          {_fmt(d.get('price_to_sales'))}",
        f"  EV/EBITDA:    {_fmt(d.get('ev_to_ebitda'))}",
        "",
        "Profitability:",
        f"  ROE:              {_pct(d.get('roe'))}",
        f"  ROA:              {_pct(d.get('roa'))}",
        f"  Profit Margin:    {_pct(d.get('profit_margin'))}",
        f"  Operating Margin: {_pct(d.get('operating_margin'))}",
        f"  Gross Margin:     {_pct(d.get('gross_margin'))}",
        "",
        "Growth:",
        f"  Revenue:  {_pct(d.get('revenue_growth'))}",
        f"  Earnings: {_pct(d.get('earnings_growth'))}",
        "",
        "Financial Health:",
        f"  Debt/Equity:   {_fmt(d.get('debt_to_equity'))}",
        f"  Current Ratio: {_fmt(d.get('current_ratio'))}",
        f"  Quick Ratio:   {_fmt(d.get('quick_ratio'))}",
        f"  Total Debt:    {_fmt(d.get('total_debt'))}",
        f"  Total Cash:    {_fmt(d.get('total_cash'))}",
        f"  Free Cash Flow:{_fmt(d.get('free_cashflow'))}",
        "",
        "Dividends:",
        f"  Yield:        {_pct(d.get('dividend_yield'))}",
        f"  Payout Ratio: {_pct(d.get('payout_ratio'))}",
        "",
        "Price Context:",
        f"  Current:  {_fmt(d.get('current_price'))}",
        f"  52w High: {_fmt(d.get('fifty_two_week_high'))}",
        f"  52w Low:  {_fmt(d.get('fifty_two_week_low'))}",
        f"  Beta:     {_fmt(d.get('beta'))}",
    ]
    return "\n".join(lines)


def format_stock_info(tech, fund) -> str:
    name = fund.company_name or tech.symbol
    lines = [
        f"Stock Summary: {name} ({tech.symbol})",
        f"{'=' * 50}",
        f"Price: {tech.price}  |  Trend: {tech.trend}",
        f"RSI: {_fmt(tech.rsi_14)}  |  P/E: {_fmt(fund.trailing_pe)}  |  Fwd P/E: {_fmt(fund.forward_pe)}",
        f"Sector: {fund.sector or 'N/A'}  |  Market Cap: {_fmt(fund.market_cap)}",
    ]
    if tech.macd:
        lines.append(f"MACD Histogram: {tech.macd['histogram']}")
    lines.append(f"52w Range: {_fmt(fund.fifty_two_week_low)} - {_fmt(fund.fifty_two_week_high)}")
    dv = fund.dividend_yield
    lines.append(f"Dividend Yield: {_pct(dv)}")
    lines.append(f"ROE: {_pct(fund.roe)}  |  Debt/Equity: {_fmt(fund.debt_to_equity)}")
    lines.append(f"Revenue Growth: {_pct(fund.revenue_growth)}  |  Earnings Growth: {_pct(fund.earnings_growth)}")
    return "\n".join(lines)


def format_news(news_items: list[dict]) -> str:
    if not news_items:
        return "No recent news found."
    lines = ["Recent News:", ""]
    for item in news_items[:15]:
        content = item.get("content", item)  # fallback to old flat structure
        title = content.get("title", "No title")
        provider = content.get("provider") or {}
        publisher = provider.get("displayName", "Unknown")
        click_through = content.get("clickThroughUrl") or {}
        canonical = content.get("canonicalUrl") or {}
        link = click_through.get("url") or canonical.get("url") or content.get("previewUrl", "")
        pub_date = content.get("pubDate", "Unknown")
        lines.append(f"  - [{pub_date}] [{publisher}] {title}")
        if link:
            lines.append(f"    {link}")
    return "\n".join(lines)


def format_extended_news(news_items: list[dict], symbol: str, timelimit: str) -> str:
    timelimit_labels = {"d": "last day", "w": "last week", "m": "last month"}
    period_label = timelimit_labels.get(timelimit, timelimit)

    if not news_items:
        return f"No extended news found for {symbol} ({period_label})."

    lines = [
        f"Extended News: {symbol} — {period_label}",
        f"Found {len(news_items)} articles",
        "",
    ]
    for i, item in enumerate(news_items, 1):
        date = item.get("date", "Unknown")[:10]
        source = item.get("source", "Unknown")
        title = item.get("title", "No title")
        body = item.get("body", "")
        if len(body) > 200:
            body = body[:200] + "..."
        url = item.get("url", "")
        lines.append(f"{i}. [{date}] [{source}] {title}")
        if body:
            lines.append(f"   {body}")
        if url:
            lines.append(f"   {url}")
        lines.append("")
    return "\n".join(lines)


def format_analyst_ratings(recs_data: dict) -> str:
    lines = ["Analyst Ratings:", ""]

    recs = recs_data.get("recommendations")
    if recs is not None and hasattr(recs, "empty") and not recs.empty:
        latest = recs.tail(5)
        lines.append("Recent Recommendations Summary:")
        lines.append(str(latest.to_string()))
        lines.append("")

    upgrades = recs_data.get("upgrades_downgrades")
    if upgrades is not None and hasattr(upgrades, "empty") and not upgrades.empty:
        latest_ud = upgrades.tail(10)
        lines.append("Recent Upgrades/Downgrades:")
        lines.append(str(latest_ud.to_string()))

    if len(lines) == 2:
        lines.append("No analyst data available.")

    return "\n".join(lines)
