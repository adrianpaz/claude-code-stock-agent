from dataclasses import dataclass, field

from stock_agent.analysis.indicators import (
    calc_atr,
    calc_bollinger,
    calc_ema,
    calc_macd,
    calc_obv,
    calc_rsi,
    calc_sma,
    detect_candlestick_patterns,
)
from stock_agent.data.fetcher import StockDataFetcher


@dataclass
class TechnicalSnapshot:
    symbol: str
    price: float
    rsi_14: float | None = None
    macd: dict | None = None
    sma_20: float | None = None
    sma_50: float | None = None
    sma_200: float | None = None
    ema_12: float | None = None
    ema_26: float | None = None
    bollinger: dict | None = None
    atr_14: float | None = None
    volume_avg_20: float | None = None
    volume_ratio: float | None = None
    obv: float | None = None
    candlestick_patterns: list[str] = field(default_factory=list)
    trend: str | None = None

    def to_dict(self) -> dict:
        result = {}
        for k, v in self.__dict__.items():
            if v is not None and v != []:
                result[k] = v
        return result


class TechnicalAnalyzer:
    def __init__(self, fetcher: StockDataFetcher):
        self.fetcher = fetcher

    def analyze(self, symbol: str, period: str = "6mo") -> TechnicalSnapshot:
        df = self.fetcher.get_history(symbol, period=period)
        if df.empty or len(df) < 5:
            return TechnicalSnapshot(symbol=symbol, price=0.0)

        close = df["Close"]
        volume = df["Volume"]
        high = df["High"]
        low = df["Low"]
        open_ = df["Open"]

        price = round(float(close.iloc[-1]), 2)
        sma_50 = calc_sma(close, 50)
        sma_200 = calc_sma(close, 200)

        vol_avg = float(volume.tail(20).mean()) if len(volume) >= 20 else None
        vol_ratio = None
        if vol_avg and vol_avg > 0:
            vol_ratio = round(float(volume.iloc[-1]) / vol_avg, 2)

        trend = "neutral"
        if sma_50 is not None and sma_200 is not None:
            if sma_50 > sma_200:
                trend = "bullish"
            elif sma_50 < sma_200:
                trend = "bearish"

        return TechnicalSnapshot(
            symbol=symbol,
            price=price,
            rsi_14=calc_rsi(close),
            macd=calc_macd(close),
            sma_20=calc_sma(close, 20),
            sma_50=sma_50,
            sma_200=sma_200,
            ema_12=calc_ema(close, 12),
            ema_26=calc_ema(close, 26),
            bollinger=calc_bollinger(close),
            atr_14=calc_atr(high, low, close),
            volume_avg_20=round(vol_avg, 0) if vol_avg else None,
            volume_ratio=vol_ratio,
            obv=calc_obv(close, volume),
            candlestick_patterns=detect_candlestick_patterns(open_, high, low, close),
            trend=trend,
        )
