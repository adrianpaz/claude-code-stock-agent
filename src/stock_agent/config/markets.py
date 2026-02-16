"""Stock universe definitions by market/index."""

import logging

logger = logging.getLogger(__name__)

MARKETS: dict[str, dict] = {
    "dow30": {
        "name": "Dow Jones 30",
        "country": "US",
        "description": "30 largest US industrial companies",
        "symbols": [
            "AAPL", "AMGN", "AXP", "BA", "CAT", "CRM", "CSCO", "CVX",
            "DIS", "DOW", "GS", "HD", "HON", "IBM", "INTC", "JNJ",
            "JPM", "KO", "MCD", "MMM", "MRK", "MSFT", "NKE", "PG",
            "TRV", "UNH", "V", "VZ", "WBA", "WMT",
        ],
    },
    "nasdaq100": {
        "name": "NASDAQ 100",
        "country": "US",
        "description": "100 largest non-financial NASDAQ companies",
        "symbols": [],
        "source": "dynamic",
    },
    "sp500": {
        "name": "S&P 500",
        "country": "US",
        "description": "500 largest US companies",
        "symbols": [],
        "source": "dynamic",
    },
    "wig": {
        "name": "WIG",
        "country": "PL",
        "description": "All companies on Warsaw Stock Exchange main market",
        "symbols": [],
        "source": "dynamic",
    },
    "wig20": {
        "name": "WIG20",
        "country": "PL",
        "description": "20 largest companies on Warsaw Stock Exchange",
        "symbols": [
            "ALE.WA", "ACP.WA", "CCC.WA", "CDR.WA", "CPS.WA",
            "DNP.WA", "JSW.WA", "KGH.WA", "KRU.WA", "KTY.WA",
            "LPP.WA", "MBK.WA", "OPL.WA", "PEO.WA", "PGE.WA",
            "PKN.WA", "PKO.WA", "PZU.WA", "SPL.WA", "PCO.WA",
        ],
    },
    "mwig40": {
        "name": "mWIG40",
        "country": "PL",
        "description": "40 medium-cap Polish stocks",
        "symbols": [
            "11B.WA", "ABE.WA", "ABS.WA", "ALR.WA", "AMC.WA",
            "APR.WA", "ASE.WA", "ATT.WA", "BDX.WA", "BHW.WA",
            "BNP.WA", "CAR.WA", "CIE.WA", "CMR.WA", "DEV.WA",
            "DOM.WA", "ECH.WA", "ENA.WA", "ERB.WA", "EUR.WA",
            "GPW.WA", "GRN.WA", "HUG.WA", "ING.WA", "KGN.WA",
            "KRU.WA", "MAB.WA", "MIL.WA", "NEU.WA", "OPN.WA",
            "PEP.WA", "PKP.WA", "TEN.WA", "TOA.WA", "TPE.WA",
            "VRG.WA", "WPL.WA", "WTN.WA", "XTB.WA", "ZEP.WA",
        ],
    },
    "dax40": {
        "name": "DAX 40",
        "country": "DE",
        "description": "40 largest German companies",
        "symbols": [
            "ADS.DE", "AIR.DE", "ALV.DE", "BAS.DE", "BAYN.DE", "BEI.DE",
            "BMW.DE", "CON.DE", "1COV.DE", "DTG.DE", "DBK.DE", "DB1.DE",
            "DHL.DE", "DTE.DE", "EOAN.DE", "FRE.DE", "HEI.DE",
            "HEN3.DE", "IFX.DE", "MBG.DE", "MRK.DE", "MTX.DE", "MUV2.DE",
            "P911.DE", "PAH3.DE", "QIA.DE", "RHM.DE", "RWE.DE", "SAP.DE",
            "SRT3.DE", "SIE.DE", "ENR.DE", "SHL.DE", "SY1.DE", "BNR.DE",
            "VNA.DE", "VOW3.DE", "ZAL.DE",
        ],
    },
    "ftse100": {
        "name": "FTSE 100",
        "country": "GB",
        "description": "100 largest UK companies",
        "symbols": [],
        "source": "dynamic",
    },
    "cac40": {
        "name": "CAC 40",
        "country": "FR",
        "description": "40 largest French companies",
        "symbols": [
            "AI.PA", "AIR.PA", "ALO.PA", "MT.PA", "ATO.PA",
            "CS.PA", "BNP.PA", "EN.PA", "CAP.PA", "CA.PA",
            "ACA.PA", "BN.PA", "DSY.PA", "ENGI.PA", "EL.PA",
            "ERF.PA", "RMS.PA", "KER.PA", "LR.PA", "MC.PA",
            "ML.PA", "ORA.PA", "RI.PA", "PUB.PA", "RNO.PA",
            "SAF.PA", "SGO.PA", "SAN.PA", "SU.PA", "GLE.PA",
            "STLAP.PA", "STM.PA", "TEP.PA", "HO.PA", "TTE.PA",
            "URW.PA", "VIE.PA", "DG.PA", "VIV.PA", "WLN.PA",
        ],
    },
    "nikkei225": {
        "name": "Nikkei 225",
        "country": "JP",
        "description": "225 largest Japanese companies",
        "symbols": [],
        "source": "dynamic",
    },
    "hang_seng": {
        "name": "Hang Seng",
        "country": "HK",
        "description": "Major Hong Kong companies",
        "symbols": [],
        "source": "dynamic",
    },
}


def _load_sp500_symbols() -> list[str]:
    try:
        import pandas as pd

        tables = pd.read_html(
            "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
        )
        symbols = tables[0]["Symbol"].tolist()
        return [s.replace(".", "-") for s in symbols]
    except Exception as e:
        logger.warning("Failed to load S&P 500 from Wikipedia: %s", e)
        return []


def _load_nasdaq100_symbols() -> list[str]:
    try:
        import pandas as pd

        tables = pd.read_html(
            "https://en.wikipedia.org/wiki/Nasdaq-100"
        )
        for table in tables:
            if "Ticker" in table.columns:
                return table["Ticker"].tolist()
            if "Symbol" in table.columns:
                return table["Symbol"].tolist()
        return []
    except Exception as e:
        logger.warning("Failed to load NASDAQ 100 from Wikipedia: %s", e)
        return []


def _load_ftse100_symbols() -> list[str]:
    try:
        import pandas as pd

        tables = pd.read_html(
            "https://en.wikipedia.org/wiki/FTSE_100_Index"
        )
        for table in tables:
            for col in ("EPIC", "Ticker"):
                if col in table.columns:
                    symbols = table[col].dropna().astype(str).tolist()
                    return [f"{s.strip()}.L" for s in symbols if s.strip()]
        return []
    except Exception as e:
        logger.warning("Failed to load FTSE 100 from Wikipedia: %s", e)
        return []


def _load_nikkei225_symbols() -> list[str]:
    try:
        import pandas as pd

        tables = pd.read_html(
            "https://en.wikipedia.org/wiki/Nikkei_225"
        )
        symbols = []
        for table in tables:
            for col in ("Ticker symbol", "Stock code", "Code"):
                if col in table.columns:
                    codes = table[col].dropna().astype(str).tolist()
                    for code in codes:
                        code = code.strip()
                        if code.isdigit() and len(code) == 4:
                            symbols.append(f"{code}.T")
                    break
        return symbols
    except Exception as e:
        logger.warning("Failed to load Nikkei 225 from Wikipedia: %s", e)
        return []


def _load_hang_seng_symbols() -> list[str]:
    try:
        import pandas as pd

        tables = pd.read_html(
            "https://en.wikipedia.org/wiki/Hang_Seng_Index"
        )
        for table in tables:
            for col in ("Stock code", "Ticker", "Code"):
                if col in table.columns:
                    codes = table[col].dropna().astype(str).tolist()
                    symbols = []
                    for code in codes:
                        code = code.strip().lstrip("0")
                        if code.isdigit():
                            symbols.append(f"{code.zfill(4)}.HK")
                    if symbols:
                        return symbols
        return []
    except Exception as e:
        logger.warning("Failed to load Hang Seng from Wikipedia: %s", e)
        return []


def _load_wig_symbols() -> list[str]:
    try:
        import pandas as pd

        tables = pd.read_html("https://stooq.pl/t/?i=532")
        for table in tables:
            for col in table.columns:
                if "symbol" in str(col).lower() or "nazwa" in str(col).lower():
                    symbols = table[col].dropna().astype(str).tolist()
                    if symbols:
                        return [f"{s.strip()}.WA" for s in symbols if s.strip()]
            # Fallback: try first column if no named column found
            if len(table.columns) > 0:
                symbols = table.iloc[:, 0].dropna().astype(str).tolist()
                if symbols:
                    return [f"{s.strip()}.WA" for s in symbols if s.strip()]
        return []
    except Exception as e:
        logger.warning("Failed to load WIG from stooq.pl: %s", e)
        return []


_DYNAMIC_LOADERS: dict[str, callable] = {
    "sp500": _load_sp500_symbols,
    "nasdaq100": _load_nasdaq100_symbols,
    "ftse100": _load_ftse100_symbols,
    "nikkei225": _load_nikkei225_symbols,
    "hang_seng": _load_hang_seng_symbols,
    "wig": _load_wig_symbols,
}


def get_symbols(market_id: str) -> list[str]:
    """Get list of symbols for a market/index. Loads dynamically if needed."""
    market = MARKETS.get(market_id)
    if not market:
        raise ValueError(f"Unknown market: {market_id}")

    if not market["symbols"] and market.get("source") == "dynamic":
        loader = _DYNAMIC_LOADERS.get(market_id)
        if loader:
            market["symbols"] = loader()

    return market["symbols"]


def list_markets() -> list[dict]:
    return [
        {
            "id": k,
            "name": v["name"],
            "country": v["country"],
            "count": len(v["symbols"]),
            "description": v.get("description", ""),
            "dynamic": v.get("source") == "dynamic",
        }
        for k, v in MARKETS.items()
    ]
