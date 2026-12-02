"""
AI Memory - Performance context to enrich AI prompts

Fetches historical backtesting data to give the AI context about:
- Recent accuracy of the system (to calibrate confidence)
- Performance by regime (to adjust recommendations)
- History of the specific ticker (to avoid repeated mistakes)
- Patterns that worked/failed
"""

from typing import Dict, Optional
from analysis.backtesting import _get_db


def get_ai_memory_context(ticker: str, regime: str = None) -> str:
    """
    Generates a text block with memory context for the AI prompt.

    Args:
        ticker: Stock being analyzed
        regime: Current market regime (optional)

    Returns:
        Formatted string to insert into the prompt
    """
    conn = _get_db()
    try:
        sections = []

        # --- Recent overall accuracy ---
        accuracy = _get_recent_accuracy(conn)
        if accuracy:
            sections.append(accuracy)

        # --- History of this ticker ---
        ticker_history = _get_ticker_history(conn, ticker)
        if ticker_history:
            sections.append(ticker_history)

        # --- Performance by regime ---
        if regime:
            regime_ctx = _get_regime_context(conn, regime)
            if regime_ctx:
                sections.append(regime_ctx)

        if not sections:
            return ""

        header = """
## SEÇÃO 13: MEMÓRIA DO SISTEMA (FEEDBACK LOOP)
IMPORTANTE: Use estes dados históricos para calibrar sua confiança.
Se o sistema errou em situações parecidas, seja mais conservador.
Se acertou consistentemente, pode confiar mais.
"""
        return header + "\n".join(sections)

    finally:
        conn.close()


def _get_recent_accuracy(conn) -> Optional[str]:
    """Accuracy of the last 50 evaluated recommendations."""
    rows = conn.execute("""
        SELECT recommendation, return_5d, return_20d
        FROM recommendations
        WHERE return_5d IS NOT NULL
        ORDER BY timestamp DESC
        LIMIT 50
    """).fetchall()

    if not rows:
        return None

    total = len(rows)
    buys = [r for r in rows if r["recommendation"] == "COMPRA"]
    avoids = [r for r in rows if r["recommendation"] in ("EVITAR", "VENDA")]

    buy_correct = sum(1 for r in buys if r["return_5d"] and r["return_5d"] > 0)
    buy_returns = [r["return_5d"] for r in buys if r["return_5d"] is not None]
    avoid_correct = sum(1 for r in avoids if r["return_5d"] and r["return_5d"] < 0)

    total_buys = len(buys)
    total_avoids = len(avoids)

    text = f"""
### Performance Recente do Sistema (últimas {total} avaliadas)
- Compras: {total_buys} recomendações, {round(buy_correct/total_buys*100, 1) if total_buys else 0}% acertaram em 5d
- Retorno médio das compras (5d): {round(sum(buy_returns)/len(buy_returns), 2) if buy_returns else 'N/A'}%
- Evitadas: {total_avoids} recomendações, {round(avoid_correct/total_avoids*100, 1) if total_avoids else 0}% corretas
"""
    return text


def _get_ticker_history(conn, ticker: str) -> Optional[str]:
    """Latest recommendations for this specific ticker."""
    rows = conn.execute("""
        SELECT recommendation, score, stars, regime, structure,
               return_5d, return_20d, timestamp
        FROM recommendations
        WHERE ticker = ?
        ORDER BY timestamp DESC
        LIMIT 5
    """, (ticker,)).fetchall()

    if not rows:
        return None

    lines = [f"\n### Histórico deste Ticker ({ticker}) - Últimas {len(rows)} análises"]
    for r in rows:
        ret_5d = f"{r['return_5d']:+.1f}%" if r["return_5d"] is not None else "pendente"
        ret_20d = f"{r['return_20d']:+.1f}%" if r["return_20d"] is not None else "pendente"
        date = r["timestamp"][:10] if r["timestamp"] else "?"
        lines.append(
            f"- {date}: {r['recommendation']} (score {r['score']}, {r['stars']}★) "
            f"| Regime: {r['regime'] or 'N/A'} | Ret 5d: {ret_5d}, 20d: {ret_20d}"
        )

    correct = sum(1 for r in rows if r["return_5d"] is not None and (
        (r["recommendation"] == "COMPRA" and r["return_5d"] > 0) or
        (r["recommendation"] in ("EVITAR", "VENDA") and r["return_5d"] < 0)
    ))
    evaluated = sum(1 for r in rows if r["return_5d"] is not None)
    if evaluated > 0:
        lines.append(f"- Acurácia neste ticker: {correct}/{evaluated} ({round(correct/evaluated*100, 1)}%)")

    return "\n".join(lines)


def _get_regime_context(conn, regime: str) -> Optional[str]:
    """System performance in this market regime."""
    rows = conn.execute("""
        SELECT recommendation, return_5d
        FROM recommendations
        WHERE regime = ? AND return_5d IS NOT NULL
        ORDER BY timestamp DESC
        LIMIT 30
    """, (regime,)).fetchall()

    if not rows:
        return None

    total = len(rows)
    buys = [r for r in rows if r["recommendation"] == "COMPRA"]
    buy_correct = sum(1 for r in buys if r["return_5d"] and r["return_5d"] > 0)
    buy_returns = [r["return_5d"] for r in buys if r["return_5d"] is not None]

    text = f"""
### Performance no Regime Atual ({regime})
- {total} análises anteriores neste regime
- Compras: {len(buys)}, {round(buy_correct/len(buys)*100, 1) if buys else 0}% acertaram
- Retorno médio: {round(sum(buy_returns)/len(buy_returns), 2) if buy_returns else 'N/A'}%
"""

    if buys and buy_returns:
        avg_ret = sum(buy_returns) / len(buy_returns)
        if avg_ret < -1:
            text += "⚠️ ATENÇÃO: O sistema teve retorno negativo médio neste regime. Seja conservador.\n"
        elif avg_ret > 3:
            text += "✅ O sistema performou bem neste regime. Pode manter confiança.\n"

    return text
