"""
Scanner Validation - Cross-check of opportunities against technical indicators.

Synchronous, inline validation (no I/O) that runs before saving each opportunity.
"""

import json
from typing import Dict, List


# --- Layer 1: System Validation (inline, no I/O) ---

# Opportunity types that are exceptions for certain checks
_BEARISH_STRUCTURE_EXEMPT = {"OVERSOLD_DIVERGENCE", "SMART_MONEY_DIVERGENCE"}
_BEARISH_REGIME_EXEMPT = {"OVERSOLD_DIVERGENCE"}
_DISTRIBUTION_APPLICABLE = {"INSTITUTIONAL_ACCUMULATION", "WYCKOFF_SPRING"}
_VOLUME_DRY_APPLICABLE = {"VOLUME_BREAKOUT", "WYCKOFF_SPRING"}


def validate_opportunity_system(opportunity: Dict, ctx: Dict) -> Dict:
    """
    Cross-check opportunity against technical indicators.

    Runs inline (fast, no I/O). Returns validation fields to merge into opportunity.

    Args:
        opportunity: Detected opportunity dict (has opportunity_type, score, etc.)
        ctx: Analysis context dict (has rsi, macd, structure, regime, etc.)

    Returns:
        Dict with system_validation_score, system_validation_status,
        system_validation_checks (JSON), system_validation_summary
    """
    opp_type = opportunity.get("opportunity_type", "")
    checks: List[Dict] = []

    rsi = ctx.get("rsi", 50)
    macd_val = ctx.get("macd", 0)
    macd_sig = ctx.get("macd_signal", 0)
    macd_hist = ctx.get("macd_histogram", 0)
    structure = ctx.get("structure", {})
    regime = ctx.get("regime", {})
    confluence = ctx.get("confluence", {})
    volume_ratio = ctx.get("volume_ratio", 1.0)
    distribution = ctx.get("distribution", False)

    structure_type = structure.get("structure_type", "RANGING") if isinstance(structure, dict) else "RANGING"
    regime_type = regime.get("regime_type", "") if isinstance(regime, dict) else ""
    regime_strength = regime.get("strength", "") if isinstance(regime, dict) else ""
    confluence_direction = confluence.get("direction", "") if isinstance(confluence, dict) else ""

    # 1. RSI Overbought (weight 15)
    checks.append({
        "name": "RSI Overbought",
        "weight": 15,
        "applicable": True,
        "passed": rsi <= 75,
        "reason": f"RSI {rsi:.0f} > 75" if rsi > 75 else f"RSI {rsi:.0f} OK",
    })

    # 2. RSI Extreme (weight 20)
    checks.append({
        "name": "RSI Extreme",
        "weight": 20,
        "applicable": True,
        "passed": rsi <= 85,
        "reason": f"RSI {rsi:.0f} > 85 (critico)" if rsi > 85 else f"RSI {rsi:.0f} OK",
    })

    # 3. Bearish Structure (weight 15)
    applicable = opp_type not in _BEARISH_STRUCTURE_EXEMPT
    passed = structure_type != "BEARISH" if applicable else True
    checks.append({
        "name": "Bearish Structure",
        "weight": 15,
        "applicable": applicable,
        "passed": passed,
        "reason": f"Estrutura {structure_type}" if applicable else "N/A",
    })

    # 4. Bearish Regime (weight 15)
    applicable = opp_type not in _BEARISH_REGIME_EXEMPT
    is_bearish_regime = (
        regime_type == "TRENDING_DOWN"
        and regime_strength in ("STRONG", "VERY_STRONG")
    )
    passed = not is_bearish_regime if applicable else True
    checks.append({
        "name": "Bearish Regime",
        "weight": 15,
        "applicable": applicable,
        "passed": passed,
        "reason": f"Regime {regime_type} {regime_strength}" if applicable else "N/A",
    })

    # 5. MACD Bearish (weight 10)
    macd_bearish = macd_hist < 0 and macd_val < macd_sig
    checks.append({
        "name": "MACD Bearish",
        "weight": 10,
        "applicable": True,
        "passed": not macd_bearish,
        "reason": "MACD bearish crossover" if macd_bearish else "MACD OK",
    })

    # 6. Distribution Active (weight 10)
    applicable = opp_type in _DISTRIBUTION_APPLICABLE
    passed = not distribution if applicable else True
    checks.append({
        "name": "Distribution Active",
        "weight": 10,
        "applicable": applicable,
        "passed": passed,
        "reason": "Distribuicao ativa" if (applicable and not passed) else ("N/A" if not applicable else "Sem distribuicao"),
    })

    # 7. Confluence Alignment (weight 10)
    confluence_ok = confluence_direction in ("bullish", "BULLISH", "")
    checks.append({
        "name": "Confluence Alignment",
        "weight": 10,
        "applicable": True,
        "passed": confluence_ok,
        "reason": f"Confluencia {confluence_direction}" if not confluence_ok else "Confluencia OK",
    })

    # 8. Low Volume (weight 5)
    applicable = opp_type in _VOLUME_DRY_APPLICABLE
    passed = volume_ratio >= 0.7 if applicable else True
    checks.append({
        "name": "Volume Seco",
        "weight": 5,
        "applicable": applicable,
        "passed": passed,
        "reason": f"Volume ratio {volume_ratio:.2f} < 0.7" if (applicable and not passed) else ("N/A" if not applicable else f"Volume ratio {volume_ratio:.2f} OK"),
    })

    # Calculate score
    total_weight = sum(c["weight"] for c in checks if c["applicable"])
    passed_weight = sum(c["weight"] for c in checks if c["applicable"] and c["passed"])
    score = round((passed_weight / total_weight) * 100) if total_weight > 0 else 100

    # Status
    if score >= 60:
        status = "VALIDATED"
    elif score >= 30:
        status = "WARNING"
    else:
        status = "REJECTED"

    # Summary
    applicable_checks = [c for c in checks if c["applicable"]]
    passed_count = sum(1 for c in applicable_checks if c["passed"])
    total_count = len(applicable_checks)
    failed_names = [c["name"] for c in applicable_checks if not c["passed"]]
    summary = f"{passed_count}/{total_count} checks passed."
    if failed_names:
        summary += " " + ", ".join(failed_names) + "."

    # Compact checks for storage (only name, passed, reason)
    checks_compact = [
        {"name": c["name"], "passed": c["passed"], "reason": c["reason"]}
        for c in checks
        if c["applicable"]
    ]

    return {
        "system_validation_score": score,
        "system_validation_status": status,
        "system_validation_checks": json.dumps(checks_compact),
        "system_validation_summary": summary,
    }
