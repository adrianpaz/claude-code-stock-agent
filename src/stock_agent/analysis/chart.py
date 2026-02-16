"""Technical analysis chart generator — 6-panel layout."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

from stock_agent.data.fetcher import StockDataFetcher


# ── colours ──────────────────────────────────────────────────────────
BG = "#0e1117"
PANEL_BG = "#161b22"
GRID_CLR = "#1e2633"
TEXT_CLR = "#c9d1d9"
UP_CLR = "#26a641"
DOWN_CLR = "#f85149"
SMA20_CLR = "#58a6ff"
SMA50_CLR = "#f0883e"
SMA200_CLR = "#bc8cff"
BB_CLR = "#3fb9504a"
MACD_CLR = "#58a6ff"
SIGNAL_CLR = "#f0883e"
STOCH_K_CLR = "#58a6ff"
STOCH_D_CLR = "#f0883e"
OBV_CLR = "#58a6ff"
SUPPORT_CLR = "#26a641"
RESIST_CLR = "#f85149"
PRICE_LINE_CLR = "#e3b341"


# ── indicator helpers (series-level, for chart plotting) ─────────────

def _sma(s: pd.Series, n: int) -> pd.Series:
    return s.rolling(n).mean()


def _ema(s: pd.Series, n: int) -> pd.Series:
    return s.ewm(span=n, adjust=False).mean()


def _rsi(close: pd.Series, n: int = 14) -> pd.Series:
    delta = close.diff()
    gain = delta.where(delta > 0, 0.0)
    loss = (-delta).where(delta < 0, 0.0)
    avg_gain = gain.ewm(alpha=1 / n, min_periods=n, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / n, min_periods=n, adjust=False).mean()
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))


def _macd(close: pd.Series, fast: int = 12, slow: int = 26, sig: int = 9):
    ema_f = close.ewm(span=fast, adjust=False).mean()
    ema_s = close.ewm(span=slow, adjust=False).mean()
    macd_line = ema_f - ema_s
    signal_line = macd_line.ewm(span=sig, adjust=False).mean()
    histogram = macd_line - signal_line
    return macd_line, signal_line, histogram


def _stochastic(high: pd.Series, low: pd.Series, close: pd.Series,
                k_period: int = 14, d_period: int = 3):
    lowest = low.rolling(k_period).min()
    highest = high.rolling(k_period).max()
    k = 100 * (close - lowest) / (highest - lowest)
    d = k.rolling(d_period).mean()
    return k, d


def _obv(close: pd.Series, volume: pd.Series) -> pd.Series:
    direction = np.sign(close.diff())
    return (volume * direction).cumsum()


def _bollinger(close: pd.Series, n: int = 20, nstd: float = 2.0):
    mid = close.rolling(n).mean()
    std = close.rolling(n).std()
    return mid, mid + nstd * std, mid - nstd * std


def _support_resistance(close: pd.Series, high: pd.Series, low: pd.Series):
    """Return dict with support/resistance levels from 1m, 3m, 52w extremes."""
    levels: dict[str, float] = {}
    for label, n in [("1m", 21), ("3m", 63), ("52w", 252)]:
        sl = slice(-min(n, len(close)), None)
        levels[f"low_{label}"] = float(low.iloc[sl].min())
        levels[f"high_{label}"] = float(high.iloc[sl].max())
    return levels


# ── main chart function ─────────────────────────────────────────────

def generate_technical_chart(
    symbol: str,
    period: str = "1y",
    output_path: str | None = None,
) -> str:
    """Generate a 6-panel technical analysis chart and save as PNG.

    Returns the path to the saved file.
    """
    fetcher = StockDataFetcher()
    df = fetcher.get_history(symbol, period=period)

    if df.empty or len(df) < 20:
        raise ValueError(f"Za malo danych dla {symbol} (period={period})")

    close = df["Close"]
    high = df["High"]
    low = df["Low"]
    open_ = df["Open"]
    volume = df["Volume"]
    dates = df.index

    # indicators
    sma20 = _sma(close, 20)
    sma50 = _sma(close, 50)
    sma200 = _sma(close, 200)
    bb_mid, bb_upper, bb_lower = _bollinger(close)
    rsi = _rsi(close)
    macd_line, macd_signal, macd_hist = _macd(close)
    stoch_k, stoch_d = _stochastic(high, low, close)
    obv = _obv(close, volume)
    vol_ma20 = _sma(volume, 20)
    levels = _support_resistance(close, high, low)

    cur_price = float(close.iloc[-1])
    cur_rsi = float(rsi.iloc[-1]) if pd.notna(rsi.iloc[-1]) else None
    cur_macd = float(macd_line.iloc[-1]) if pd.notna(macd_line.iloc[-1]) else None
    cur_macd_sig = float(macd_signal.iloc[-1]) if pd.notna(macd_signal.iloc[-1]) else None
    cur_stoch_k = float(stoch_k.iloc[-1]) if pd.notna(stoch_k.iloc[-1]) else None

    # trend label
    s50 = float(sma50.iloc[-1]) if pd.notna(sma50.iloc[-1]) else None
    s200 = float(sma200.iloc[-1]) if pd.notna(sma200.iloc[-1]) else None
    if s50 is not None and s200 is not None:
        trend_label = "BULLISH" if s50 > s200 else "BEARISH"
    else:
        trend_label = "NEUTRAL"

    # signal heuristic
    bullish_count = 0
    bearish_count = 0
    if cur_rsi is not None:
        if cur_rsi < 30:
            bullish_count += 1
        elif cur_rsi > 70:
            bearish_count += 1
    if cur_macd is not None and cur_macd_sig is not None:
        if cur_macd > cur_macd_sig:
            bullish_count += 1
        else:
            bearish_count += 1
    if s50 is not None and s200 is not None:
        if s50 > s200:
            bullish_count += 1
        else:
            bearish_count += 1
    if cur_stoch_k is not None:
        if cur_stoch_k < 20:
            bullish_count += 1
        elif cur_stoch_k > 80:
            bearish_count += 1

    if bullish_count >= 3:
        signal_label = "BUY"
    elif bearish_count >= 3:
        signal_label = "SELL"
    else:
        signal_label = "HOLD"

    # ── figure ───────────────────────────────────────────────────────
    fig, axes = plt.subplots(
        6, 1,
        figsize=(16, 22),
        gridspec_kw={"height_ratios": [4, 1.2, 1.2, 1.2, 1.2, 1.2]},
        facecolor=BG,
    )
    for ax in axes:
        ax.set_facecolor(PANEL_BG)
        ax.tick_params(colors=TEXT_CLR, labelsize=8)
        ax.grid(True, color=GRID_CLR, linewidth=0.5, alpha=0.5)
        for spine in ax.spines.values():
            spine.set_color(GRID_CLR)
        ax.yaxis.label.set_color(TEXT_CLR)

    # ── 1. Price panel ───────────────────────────────────────────────
    ax_price = axes[0]
    # candlesticks
    colors = [UP_CLR if c >= o else DOWN_CLR
              for c, o in zip(close, open_)]
    ax_price.bar(dates, abs(close - open_), bottom=np.minimum(close, open_),
                 color=colors, width=0.6, linewidth=0)
    ax_price.vlines(dates, low, high, colors=colors, linewidth=0.5)

    ax_price.plot(dates, sma20, color=SMA20_CLR, linewidth=1, label="SMA 20", alpha=0.9)
    ax_price.plot(dates, sma50, color=SMA50_CLR, linewidth=1, label="SMA 50", alpha=0.9)
    ax_price.plot(dates, sma200, color=SMA200_CLR, linewidth=1, label="SMA 200", alpha=0.9)
    ax_price.plot(dates, bb_upper, color=SMA20_CLR, linewidth=0.5, linestyle="--", alpha=0.5)
    ax_price.plot(dates, bb_lower, color=SMA20_CLR, linewidth=0.5, linestyle="--", alpha=0.5)
    ax_price.fill_between(dates, bb_upper, bb_lower, color=BB_CLR, alpha=0.15)

    # support / resistance lines
    for key, val in levels.items():
        is_support = key.startswith("low")
        clr = SUPPORT_CLR if is_support else RESIST_CLR
        lbl = key.replace("_", " ").upper()
        ax_price.axhline(val, color=clr, linewidth=0.7, linestyle=":", alpha=0.6)
        ax_price.text(dates[-1], val, f" {lbl}: {val:.2f}",
                      fontsize=6, color=clr, va="center", ha="left")

    # current price line
    ax_price.axhline(cur_price, color=PRICE_LINE_CLR, linewidth=1, linestyle="-", alpha=0.8)
    ax_price.text(dates[0], cur_price, f" {cur_price:.2f} ",
                  fontsize=8, color=PRICE_LINE_CLR, va="center",
                  bbox=dict(boxstyle="round,pad=0.2", fc=BG, ec=PRICE_LINE_CLR, alpha=0.8))

    ax_price.set_title(f"{symbol} — Analiza Techniczna", fontsize=14, color=TEXT_CLR, pad=10)
    ax_price.legend(loc="upper left", fontsize=7, facecolor=PANEL_BG, edgecolor=GRID_CLR,
                    labelcolor=TEXT_CLR)
    ax_price.set_ylabel("Cena", fontsize=9)

    # ── 2. Volume panel ──────────────────────────────────────────────
    ax_vol = axes[1]
    vol_colors = [UP_CLR if c >= o else DOWN_CLR
                  for c, o in zip(close, open_)]
    ax_vol.bar(dates, volume, color=vol_colors, width=0.6, alpha=0.7)
    ax_vol.plot(dates, vol_ma20, color=SMA20_CLR, linewidth=1, label="Vol MA20")
    ax_vol.set_ylabel("Wolumen", fontsize=9)
    ax_vol.legend(loc="upper left", fontsize=7, facecolor=PANEL_BG, edgecolor=GRID_CLR,
                  labelcolor=TEXT_CLR)
    ax_vol.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x/1e6:.1f}M" if x >= 1e6 else f"{x/1e3:.0f}K"))

    # ── 3. RSI panel ─────────────────────────────────────────────────
    ax_rsi = axes[2]
    ax_rsi.plot(dates, rsi, color=SMA20_CLR, linewidth=1)
    ax_rsi.axhline(70, color=RESIST_CLR, linewidth=0.7, linestyle="--", alpha=0.6)
    ax_rsi.axhline(30, color=SUPPORT_CLR, linewidth=0.7, linestyle="--", alpha=0.6)
    ax_rsi.fill_between(dates, rsi, 70, where=(rsi >= 70), color=RESIST_CLR, alpha=0.2)
    ax_rsi.fill_between(dates, rsi, 30, where=(rsi <= 30), color=SUPPORT_CLR, alpha=0.2)
    ax_rsi.set_ylabel("RSI (14)", fontsize=9)
    ax_rsi.set_ylim(0, 100)

    # ── 4. MACD panel ────────────────────────────────────────────────
    ax_macd = axes[3]
    ax_macd.plot(dates, macd_line, color=MACD_CLR, linewidth=1, label="MACD")
    ax_macd.plot(dates, macd_signal, color=SIGNAL_CLR, linewidth=1, label="Signal")
    hist_colors = [UP_CLR if v >= 0 else DOWN_CLR for v in macd_hist]
    ax_macd.bar(dates, macd_hist, color=hist_colors, width=0.6, alpha=0.5)
    ax_macd.axhline(0, color=TEXT_CLR, linewidth=0.5, alpha=0.3)
    ax_macd.set_ylabel("MACD", fontsize=9)
    ax_macd.legend(loc="upper left", fontsize=7, facecolor=PANEL_BG, edgecolor=GRID_CLR,
                   labelcolor=TEXT_CLR)

    # ── 5. Stochastic panel ──────────────────────────────────────────
    ax_stoch = axes[4]
    ax_stoch.plot(dates, stoch_k, color=STOCH_K_CLR, linewidth=1, label="%K")
    ax_stoch.plot(dates, stoch_d, color=STOCH_D_CLR, linewidth=1, label="%D")
    ax_stoch.axhline(80, color=RESIST_CLR, linewidth=0.7, linestyle="--", alpha=0.6)
    ax_stoch.axhline(20, color=SUPPORT_CLR, linewidth=0.7, linestyle="--", alpha=0.6)
    ax_stoch.fill_between(dates, stoch_k, 80, where=(stoch_k >= 80), color=RESIST_CLR, alpha=0.2)
    ax_stoch.fill_between(dates, stoch_k, 20, where=(stoch_k <= 20), color=SUPPORT_CLR, alpha=0.2)
    ax_stoch.set_ylabel("Stoch (14,3)", fontsize=9)
    ax_stoch.set_ylim(0, 100)
    ax_stoch.legend(loc="upper left", fontsize=7, facecolor=PANEL_BG, edgecolor=GRID_CLR,
                    labelcolor=TEXT_CLR)

    # ── 6. OBV panel ─────────────────────────────────────────────────
    ax_obv = axes[5]
    ax_obv.plot(dates, obv, color=OBV_CLR, linewidth=1)
    ax_obv.fill_between(dates, obv, alpha=0.15, color=OBV_CLR)
    ax_obv.set_ylabel("OBV", fontsize=9)
    ax_obv.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x/1e6:.1f}M" if abs(x) >= 1e6 else f"{x/1e3:.0f}K"))

    # x-axis formatting
    for ax in axes:
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
        ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    for ax in axes[:-1]:
        ax.set_xticklabels([])

    # ── info bar at the bottom ───────────────────────────────────────
    rsi_str = f"{cur_rsi:.1f}" if cur_rsi is not None else "N/A"
    macd_str = f"{cur_macd:.4f}" if cur_macd is not None else "N/A"
    stoch_str = f"{cur_stoch_k:.1f}" if cur_stoch_k is not None else "N/A"

    info_text = (
        f"Kurs: {cur_price:.2f}  |  "
        f"RSI: {rsi_str}  |  "
        f"MACD: {macd_str}  |  "
        f"Stoch %K: {stoch_str}  |  "
        f"Trend: {trend_label}  |  "
        f"Sygnal: {signal_label}"
    )
    fig.text(0.5, 0.01, info_text, ha="center", fontsize=10, color=TEXT_CLR,
             bbox=dict(boxstyle="round,pad=0.4", fc=PANEL_BG, ec=GRID_CLR, alpha=0.9))

    plt.tight_layout(rect=[0, 0.03, 1, 1])

    # save
    if output_path is None:
        output_path = f"{symbol.replace('.', '_')}_analiza_techniczna.png"
    out = Path(output_path)
    fig.savefig(out, dpi=150, facecolor=BG, bbox_inches="tight")
    plt.close(fig)
    return str(out.resolve())


# ── CLI entry point ──────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(description="Generate technical analysis chart")
    parser.add_argument("symbol", help="Ticker symbol, e.g. CDR.WA")
    parser.add_argument("--period", default="1y", help="Data period (default: 1y)")
    parser.add_argument("--output", default=None, help="Output PNG path")
    args = parser.parse_args()

    path = generate_technical_chart(args.symbol, period=args.period, output_path=args.output)
    print(f"Chart saved: {path}")


if __name__ == "__main__":
    main()
