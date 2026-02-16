import numpy as np
import pandas as pd


def calc_rsi(close: pd.Series, period: int = 14) -> float | None:
    """Wilder's RSI calculation."""
    if len(close) < period + 1:
        return None
    delta = close.diff()
    gain = delta.where(delta > 0, 0.0)
    loss = (-delta).where(delta < 0, 0.0)
    avg_gain = gain.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    val = rsi.iloc[-1]
    return round(float(val), 2) if pd.notna(val) else None


def calc_macd(
    close: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9
) -> dict | None:
    """MACD with signal line and histogram."""
    if len(close) < slow + signal:
        return None
    ema_fast = close.ewm(span=fast, adjust=False).mean()
    ema_slow = close.ewm(span=slow, adjust=False).mean()
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    histogram = macd_line - signal_line
    return {
        "macd": round(float(macd_line.iloc[-1]), 4),
        "signal": round(float(signal_line.iloc[-1]), 4),
        "histogram": round(float(histogram.iloc[-1]), 4),
    }


def calc_sma(close: pd.Series, period: int) -> float | None:
    if len(close) < period:
        return None
    val = close.rolling(window=period).mean().iloc[-1]
    return round(float(val), 2) if pd.notna(val) else None


def calc_ema(close: pd.Series, period: int) -> float | None:
    if len(close) < period:
        return None
    val = close.ewm(span=period, adjust=False).mean().iloc[-1]
    return round(float(val), 2) if pd.notna(val) else None


def calc_bollinger(
    close: pd.Series, period: int = 20, std_dev: float = 2.0
) -> dict | None:
    if len(close) < period:
        return None
    sma = close.rolling(window=period).mean()
    std = close.rolling(window=period).std()
    upper = sma + std_dev * std
    lower = sma - std_dev * std
    return {
        "upper": round(float(upper.iloc[-1]), 2),
        "middle": round(float(sma.iloc[-1]), 2),
        "lower": round(float(lower.iloc[-1]), 2),
    }


def calc_atr(
    high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14
) -> float | None:
    if len(close) < period + 1:
        return None
    tr1 = high - low
    tr2 = (high - close.shift()).abs()
    tr3 = (low - close.shift()).abs()
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    atr = tr.rolling(window=period).mean()
    val = atr.iloc[-1]
    return round(float(val), 2) if pd.notna(val) else None


def calc_obv(close: pd.Series, volume: pd.Series) -> float | None:
    if len(close) < 2:
        return None
    direction = np.sign(close.diff())
    obv = (volume * direction).cumsum()
    return float(obv.iloc[-1])


def detect_candlestick_patterns(
    open_: pd.Series, high: pd.Series, low: pd.Series, close: pd.Series
) -> list[str]:
    """Detect common candlestick patterns on the last few candles."""
    patterns = []
    if len(close) < 3:
        return patterns

    o = float(open_.iloc[-1])
    h = float(high.iloc[-1])
    l = float(low.iloc[-1])
    c = float(close.iloc[-1])
    body = abs(c - o)
    range_ = h - l
    if range_ == 0:
        return patterns

    lower_shadow = min(o, c) - l
    upper_shadow = h - max(o, c)

    # Doji
    if body / range_ < 0.1:
        patterns.append("doji")

    # Hammer
    if lower_shadow > 2 * body and upper_shadow < body and body > 0:
        patterns.append("hammer")

    # Shooting star
    if upper_shadow > 2 * body and lower_shadow < body and body > 0:
        patterns.append("shooting_star")

    # Engulfing (2-candle)
    if len(close) >= 2:
        o1 = float(open_.iloc[-2])
        c1 = float(close.iloc[-2])
        if c > o and c1 < o1 and o <= c1 and c >= o1:
            patterns.append("bullish_engulfing")
        if c < o and c1 > o1 and o >= c1 and c <= o1:
            patterns.append("bearish_engulfing")

    return patterns
