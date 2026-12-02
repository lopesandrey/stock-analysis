"""
Volume Indicators - OBV, Volume Analysis
"""

import numpy as np
from typing import Dict, Tuple


def calculate_obv(closes: np.ndarray, volumes: np.ndarray) -> Tuple[float, str, bool]:
    """
    Calculates On Balance Volume and detects divergences.
    
    OBV accumulates volume when price rises and subtracts it when price falls.
    Confirms whether the price move has volume support.
    
    Args:
        closes: Array of closing prices
        volumes: Array of volumes
    
    Returns:
        Tuple (obv, trend, divergence)
        - obv: Current OBV value
        - trend: "BULLISH", "BEARISH", or "NEUTRAL"
        - divergence: True if there is a divergence with price
    
    Interpretation:
        OBV rising with price: Confirms uptrend
        OBV falling with price: Confirms downtrend
        Divergence: Possible reversal
    """
    if len(closes) < 20:
        return 0.0, "NEUTRAL", False
    
    obv = 0.0
    obv_history = [0.0]
    
    for i in range(1, len(closes)):
        if closes[i] > closes[i-1]:
            obv += volumes[i]
        elif closes[i] < closes[i-1]:
            obv -= volumes[i]
        obv_history.append(obv)
    
    # OBV trend (last 10 days)
    obv_recent = obv_history[-10:]
    obv_sma = np.mean(obv_recent)
    
    if obv > obv_sma * 1.02:
        obv_trend = "BULLISH"
    elif obv < obv_sma * 0.98:
        obv_trend = "BEARISH"
    else:
        obv_trend = "NEUTRAL"
    
    # Divergence
    price_trend = closes[-1] - closes[-10] > 0
    obv_direction = obv_history[-1] - obv_history[-10] > 0
    obv_divergence = price_trend != obv_direction
    
    return obv, obv_trend, obv_divergence


def calculate_volume_analysis(volumes: np.ndarray, closes: np.ndarray) -> Dict:
    """
    Complete volume analysis.
    
    Args:
        volumes: Array of volumes
        closes: Array of closing prices
    
    Returns:
        Dict with volume metrics
    """
    if len(volumes) < 20:
        return {
            "volume_ratio": 1.0,
            "volume_trend": "NEUTRAL",
            "accumulation": False,
            "distribution": False,
            "avg_volume_20": 0,
            "current_volume": 0,
            "volume_spike": False,
        }
    
    avg_volume_20 = float(np.mean(volumes[-20:]))
    avg_volume_5 = float(np.mean(volumes[-5:]))
    current_volume = float(volumes[-1])
    
    volume_ratio = avg_volume_5 / avg_volume_20 if avg_volume_20 > 0 else 1.0
    
    # Volume trend
    if volume_ratio > 1.3:
        volume_trend = "HIGH"
    elif volume_ratio < 0.7:
        volume_trend = "LOW"
    else:
        volume_trend = "NORMAL"
    
    # Volume spike (current volume well above the average)
    volume_spike = current_volume > avg_volume_20 * 2
    
    # Accumulation: price rising on high volume
    # Distribution: price falling on high volume
    price_change = closes[-1] - closes[-5]
    
    accumulation = price_change > 0 and volume_ratio > 1.2
    distribution = price_change < 0 and volume_ratio > 1.2
    
    return {
        "volume_ratio": round(volume_ratio, 2),
        "volume_trend": volume_trend,
        "accumulation": accumulation,
        "distribution": distribution,
        "avg_volume_20": int(avg_volume_20),
        "current_volume": int(current_volume),
        "volume_spike": volume_spike,
    }


def analyze_volume_price(closes: np.ndarray, volumes: np.ndarray, rsi: float) -> Dict:
    """
    Combined volume and price analysis to detect institutional patterns.
    
    Args:
        closes: Array of closing prices
        volumes: Array of volumes
        rsi: Current RSI value
    
    Returns:
        Dict with volume/price analysis
    """
    if len(closes) < 20 or len(volumes) < 20:
        return {
            "signal": "NEUTRAL",
            "description": "Dados insuficientes",
            "strength": 0,
        }
    
    avg_volume = np.mean(volumes[-20:])
    recent_avg_volume = np.mean(volumes[-5:])
    volume_ratio = recent_avg_volume / avg_volume if avg_volume > 0 else 1.0
    
    price_change_5d = (closes[-1] - closes[-5]) / closes[-5] * 100
    price_change_20d = (closes[-1] - closes[-20]) / closes[-20] * 100
    
    signal = "NEUTRAL"
    description = ""
    strength = 0
    
    # Institutional volume patterns
    
    # 1. Accumulation in an oversold region
    if rsi < 35 and volume_ratio > 1.3 and price_change_5d > 0:
        signal = "BULLISH"
        description = "Possível acumulação institucional em zona de sobrevenda"
        strength = 4
    
    # 2. Distribution in an overbought region
    elif rsi > 70 and volume_ratio > 1.5:
        signal = "BEARISH"
        description = "Possível distribuição institucional em zona de sobrecompra"
        strength = -4
    
    # 3. Rally on declining volume (false breakout)
    elif price_change_20d > 10 and volume_ratio < 0.7:
        signal = "WARNING"
        description = "Rally sem confirmação de volume - possível falso breakout"
        strength = -2
    
    # 4. Decline on rising volume (capitulation)
    elif price_change_5d < -5 and volume_ratio > 2:
        signal = "BULLISH"
        description = "Possível capitulação - volume extremo em queda"
        strength = 3
    
    # 5. Consolidation on low volume (imminent breakout)
    elif abs(price_change_5d) < 2 and volume_ratio < 0.6:
        signal = "NEUTRAL"
        description = "Consolidação com volume baixo - possível breakout"
        strength = 0
    
    # 6. Advance on rising volume (trend confirmation)
    elif price_change_5d > 3 and volume_ratio > 1.2:
        signal = "BULLISH"
        description = "Alta confirmada com volume crescente"
        strength = 3
    
    # 7. Decline on low volume (healthy correction)
    elif price_change_5d < -2 and volume_ratio < 0.8:
        signal = "NEUTRAL"
        description = "Correção com volume baixo - potencial oportunidade"
        strength = 1
    
    return {
        "signal": signal,
        "description": description,
        "strength": strength,
        "volume_ratio": round(volume_ratio, 2),
        "price_change_5d": round(price_change_5d, 2),
        "price_change_20d": round(price_change_20d, 2),
    }
