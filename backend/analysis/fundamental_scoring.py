"""
Fundamental Scoring - Calculates scores based on fundamental indicators

Categories:
- Valuation (30%): P/L, P/VP, EV/EBITDA, DY
- Profitability (30%): ROE, ROA, Margins
- Leverage (20%): Debt/Equity, Liquidity
- Growth (20%): Revenue Growth, Earnings Growth
"""

from dataclasses import dataclass, asdict
from typing import Optional, Dict, Any, List

from services.fundamental_service import FundamentalData


@dataclass
class FundamentalScores:
    """Fundamental scores by category."""
    
    valuation: int = 0          # 0-100
    profitability: int = 0      # 0-100
    debt: int = 0               # 0-100 (100 = low leverage)
    growth: int = 0             # 0-100
    total: int = 0              # 0-100 (weighted average)
    
    def to_dict(self) -> Dict[str, int]:
        """Converts to a dictionary."""
        return asdict(self)


@dataclass
class FundamentalFlag:
    """Fundamental warning flag."""
    
    code: str
    name: str
    description: str
    color: str  # "green", "yellow", "red"
    emoji: str
    
    def to_dict(self) -> Dict[str, str]:
        """Converts to a dictionary."""
        return asdict(self)


# Flag definitions
FUNDAMENTAL_FLAGS = {
    "QUALITY": FundamentalFlag(
        code="QUALITY",
        name="Qualidade",
        description="ROE > 15%, margens saudáveis, baixo endividamento",
        color="green",
        emoji="⭐"
    ),
    "UNDERVALUED": FundamentalFlag(
        code="UNDERVALUED",
        name="Subvalorizado",
        description="P/L baixo com ROE bom e crescimento positivo",
        color="green",
        emoji="💎"
    ),
    "HIGH_DIVIDEND": FundamentalFlag(
        code="HIGH_DIVIDEND",
        name="Alto Dividendo",
        description="Dividend Yield > 6% com payout sustentável",
        color="green",
        emoji="💰"
    ),
    "VALUE_TRAP": FundamentalFlag(
        code="VALUE_TRAP",
        name="Value Trap",
        description="P/L baixo mas ROE ruim e sem crescimento",
        color="red",
        emoji="⚠️"
    ),
    "DIVIDEND_TRAP": FundamentalFlag(
        code="DIVIDEND_TRAP",
        name="Dividend Trap",
        description="DY alto mas payout insustentável (>100%)",
        color="red",
        emoji="💸"
    ),
    "HIGH_LEVERAGE": FundamentalFlag(
        code="HIGH_LEVERAGE",
        name="Alto Endividamento",
        description="Dívida/PL > 150%",
        color="red",
        emoji="🏦"
    ),
    "GROWTH_EXPENSIVE": FundamentalFlag(
        code="GROWTH_EXPENSIVE",
        name="Growth Caro",
        description="Alto crescimento mas P/L muito elevado (>25)",
        color="yellow",
        emoji="📈"
    ),
    "NEGATIVE_EQUITY": FundamentalFlag(
        code="NEGATIVE_EQUITY",
        name="PL Negativo",
        description="Patrimônio líquido negativo",
        color="red",
        emoji="🚨"
    ),
    "LOW_LIQUIDITY": FundamentalFlag(
        code="LOW_LIQUIDITY",
        name="Baixa Liquidez",
        description="Liquidez corrente < 1",
        color="yellow",
        emoji="💧"
    ),
}


def calculate_valuation_score(data: FundamentalData) -> int:
    """
    Calculates valuation score (0-100).
    
    Criteria:
    - P/E between 5-12: +25
    - P/BV < 1.5: +25
    - EV/EBITDA < 8: +25
    - DY > 4%: +25
    """
    score = 0
    
    # P/E (Price/Earnings)
    pe = data.pe_ratio
    if pe is not None and pe > 0:
        if pe <= 12:
            score += 25
        elif pe <= 15:
            score += 15
        elif pe <= 20:
            score += 5
        # P/E > 20 or negative = 0 points
    
    # P/BV (Price/Book Value)
    pb = data.pb_ratio
    if pb is not None and pb > 0:
        if pb <= 1.0:
            score += 25
        elif pb <= 1.5:
            score += 20
        elif pb <= 2.0:
            score += 10
        elif pb <= 3.0:
            score += 5
    
    # EV/EBITDA
    ev_ebitda = data.ev_ebitda
    if ev_ebitda is not None and ev_ebitda > 0:
        if ev_ebitda <= 6:
            score += 25
        elif ev_ebitda <= 8:
            score += 20
        elif ev_ebitda <= 10:
            score += 10
        elif ev_ebitda <= 12:
            score += 5
    
    # Dividend Yield
    dy = data.dividend_yield
    if dy is not None and dy > 0:
        if dy >= 8:
            score += 25
        elif dy >= 6:
            score += 20
        elif dy >= 4:
            score += 15
        elif dy >= 2:
            score += 10
    
    return min(score, 100)


def calculate_profitability_score(data: FundamentalData) -> int:
    """
    Calculates profitability score (0-100).
    
    Criteria:
    - ROE > 15%: +35
    - ROA > 5%: +25
    - Net margin > 10%: +20
    - EBITDA margin > 20%: +20
    """
    score = 0
    
    # ROE (Return on Equity)
    roe = data.roe
    if roe is not None:
        if roe >= 20:
            score += 35
        elif roe >= 15:
            score += 30
        elif roe >= 10:
            score += 20
        elif roe >= 5:
            score += 10
        # Negative ROE = 0 points
    
    # ROA (Return on Assets)
    roa = data.roa
    if roa is not None:
        if roa >= 10:
            score += 25
        elif roa >= 5:
            score += 20
        elif roa >= 3:
            score += 10
        elif roa >= 1:
            score += 5
    
    # Net margin
    profit_margin = data.profit_margin
    if profit_margin is not None:
        if profit_margin >= 15:
            score += 20
        elif profit_margin >= 10:
            score += 15
        elif profit_margin >= 5:
            score += 10
        elif profit_margin >= 0:
            score += 5
    
    # EBITDA margin
    ebitda_margin = data.ebitda_margin
    if ebitda_margin is not None:
        if ebitda_margin >= 30:
            score += 20
        elif ebitda_margin >= 20:
            score += 15
        elif ebitda_margin >= 15:
            score += 10
        elif ebitda_margin >= 10:
            score += 5
    
    return min(score, 100)


def calculate_debt_score(data: FundamentalData) -> int:
    """
    Calculates leverage score (0-100).
    Starts at 100 and subtracts penalties.
    
    Criteria (penalties):
    - Debt/Equity > 100%: -20
    - Debt/Equity > 150%: -30 (additional)
    - Debt/Equity > 200%: -20 (additional)
    - Current ratio < 1: -30
    """
    score = 100
    
    # Debt/Equity
    debt_equity = data.debt_to_equity
    if debt_equity is not None:
        if debt_equity < 0:
            # Negative equity = critical situation
            score -= 50
        elif debt_equity > 200:
            score -= 70
        elif debt_equity > 150:
            score -= 50
        elif debt_equity > 100:
            score -= 20
        elif debt_equity > 50:
            score -= 10
        # < 50% = no penalty
    
    # Current ratio
    current_ratio = data.current_ratio
    if current_ratio is not None:
        if current_ratio < 0.5:
            score -= 40
        elif current_ratio < 1.0:
            score -= 30
        elif current_ratio < 1.2:
            score -= 10
        # >= 1.2 = no penalty
    
    return max(score, 0)


def calculate_growth_score(data: FundamentalData) -> int:
    """
    Calculates growth score (0-100).
    
    Criteria:
    - Revenue growing > 10%: +50
    - Earnings growing > 15%: +50
    """
    score = 0
    
    # Revenue growth
    revenue_growth = data.revenue_growth
    if revenue_growth is not None:
        if revenue_growth >= 20:
            score += 50
        elif revenue_growth >= 10:
            score += 40
        elif revenue_growth >= 5:
            score += 25
        elif revenue_growth >= 0:
            score += 10
        # Negative = 0 points
    
    # Earnings growth
    earnings_growth = data.earnings_growth
    if earnings_growth is not None:
        if earnings_growth >= 25:
            score += 50
        elif earnings_growth >= 15:
            score += 40
        elif earnings_growth >= 10:
            score += 30
        elif earnings_growth >= 0:
            score += 15
        # Negative = 0 points
    
    return min(score, 100)


def detect_flags(data: FundamentalData) -> List[FundamentalFlag]:
    """
    Detects warning flags based on the fundamental data.
    
    Args:
        data: Fundamental data
    
    Returns:
        List of detected flags
    """
    flags = []
    
    pe = data.pe_ratio
    pb = data.pb_ratio
    roe = data.roe
    dy = data.dividend_yield
    payout = data.payout_ratio
    debt_equity = data.debt_to_equity
    current_ratio = data.current_ratio
    revenue_growth = data.revenue_growth
    earnings_growth = data.earnings_growth
    profit_margin = data.profit_margin
    
    # QUALITY: ROE > 15%, good margin, low debt
    if (roe is not None and roe >= 15 and
        profit_margin is not None and profit_margin >= 10 and
        debt_equity is not None and debt_equity < 100):
        flags.append(FUNDAMENTAL_FLAGS["QUALITY"])
    
    # UNDERVALUED: low P/E with good ROE and growth
    if (pe is not None and 0 < pe <= 10 and
        roe is not None and roe >= 10 and
        (revenue_growth is not None and revenue_growth > 0 or
         earnings_growth is not None and earnings_growth > 0)):
        flags.append(FUNDAMENTAL_FLAGS["UNDERVALUED"])
    
    # HIGH_DIVIDEND: DY > 6% with a sustainable payout
    if (dy is not None and dy >= 6 and
        (payout is None or payout < 80)):
        flags.append(FUNDAMENTAL_FLAGS["HIGH_DIVIDEND"])
    
    # VALUE_TRAP: low P/E but weak fundamentals
    if (pe is not None and 0 < pe <= 8 and
        (roe is None or roe < 8) and
        (earnings_growth is None or earnings_growth <= 0)):
        flags.append(FUNDAMENTAL_FLAGS["VALUE_TRAP"])
    
    # DIVIDEND_TRAP: high DY but unsustainable payout
    if (dy is not None and dy >= 6 and
        payout is not None and payout > 100):
        flags.append(FUNDAMENTAL_FLAGS["DIVIDEND_TRAP"])
    
    # HIGH_LEVERAGE: Debt/Equity > 150%
    if debt_equity is not None and debt_equity > 150:
        flags.append(FUNDAMENTAL_FLAGS["HIGH_LEVERAGE"])
    
    # GROWTH_EXPENSIVE: high growth but high P/E
    if (pe is not None and pe > 25 and
        (revenue_growth is not None and revenue_growth > 15 or
         earnings_growth is not None and earnings_growth > 20)):
        flags.append(FUNDAMENTAL_FLAGS["GROWTH_EXPENSIVE"])
    
    # NEGATIVE_EQUITY: negative equity (negative P/BV)
    if pb is not None and pb < 0:
        flags.append(FUNDAMENTAL_FLAGS["NEGATIVE_EQUITY"])
    
    # LOW_LIQUIDITY: current ratio < 1
    if current_ratio is not None and current_ratio < 1:
        flags.append(FUNDAMENTAL_FLAGS["LOW_LIQUIDITY"])
    
    return flags


def get_interpretation(score: int) -> str:
    """
    Returns the textual interpretation of the score.
    
    Args:
        score: Total score (0-100)
    
    Returns:
        Interpretation text (in Portuguese)
    """
    if score >= 80:
        return "Muito Atrativo"
    elif score >= 65:
        return "Atrativo"
    elif score >= 50:
        return "Neutro"
    elif score >= 35:
        return "Caro"
    else:
        return "Muito Caro"


def calculate_fundamental_score(data: FundamentalData) -> Dict[str, Any]:
    """
    Calculates all fundamental scores and detects flags.
    
    Args:
        data: Fundamental data
    
    Returns:
        Dict with scores, flags and interpretation
    """
    # Calculate scores by category
    valuation = calculate_valuation_score(data)
    profitability = calculate_profitability_score(data)
    debt = calculate_debt_score(data)
    growth = calculate_growth_score(data)
    
    # Weighted total score
    # Valuation: 30%, Profitability: 30%, Debt: 20%, Growth: 20%
    total = int(
        valuation * 0.30 +
        profitability * 0.30 +
        debt * 0.20 +
        growth * 0.20
    )
    
    scores = FundamentalScores(
        valuation=valuation,
        profitability=profitability,
        debt=debt,
        growth=growth,
        total=total
    )
    
    # Detect flags
    flags = detect_flags(data)
    
    # Interpretation
    interpretation = get_interpretation(total)
    
    return {
        "scores": scores.to_dict(),
        "flags": [f.to_dict() for f in flags],
        "interpretation": interpretation
    }
