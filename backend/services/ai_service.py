"""
AI service - provider-based integration (currently Anthropic)

Enhanced module with complete prompt including all analysis data:
- Market Structure (HH/HL/LH/LL, BOS, CHOCH)
- Wyckoff Analysis (fases, eventos)
- Fair Value Gaps
- Liquidity Zones
- Volume Profile
- Divergences
- Trade Suggestions

Available providers:
- ANTHROPIC: direct connection to the Anthropic API

New providers can be added by subclassing BaseAIProvider.
"""

import json
import os
import re
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, Optional, List, Literal
from dataclasses import dataclass, field
from dotenv import load_dotenv

# Load .env from the backend directory
backend_dir = Path(__file__).parent.parent
env_path = backend_dir / ".env"
load_dotenv(env_path)

# Type for provider
AIProvider = Literal["anthropic"]


class BaseAIProvider(ABC):
    """Base interface for AI providers."""
    
    @abstractmethod
    def analyze(self, prompt: str) -> Dict:
        """Run analysis with the AI."""
        pass
    
    @staticmethod
    def _extract_json(raw_response: str) -> Optional[Dict]:
        """Extract JSON from the raw response."""
        try:
            json_match = re.search(r'\{[\s\S]*\}', raw_response)
            if json_match:
                return json.loads(json_match.group())
            return None
        except Exception:
            return None


@dataclass
class AnthropicProvider(BaseAIProvider):
    """Provider using the Anthropic API directly."""
    
    model: str = "claude-sonnet-4-20250514"
    api_key: str = field(default_factory=lambda: os.getenv("ANTHROPIC_API_KEY", ""))
    max_tokens: int = 6000
    
    def analyze(self, prompt: str) -> Dict:
        """Run analysis using the Anthropic Claude API directly."""
        try:
            import anthropic
            
            if not self.api_key:
                return {
                    "success": False,
                    "error": "ANTHROPIC_API_KEY não configurada",
                    "data": None,
                    "provider": "anthropic",
                }
            
            client = anthropic.Anthropic(api_key=self.api_key)
            
            message = client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                messages=[{"role": "user", "content": prompt}]
            )
            
            raw_response = message.content[0].text
            data = self._extract_json(raw_response)
            
            return {
                "success": True,
                "data": data,
                "raw": raw_response,
                "provider": "anthropic",
            }
            
        except ImportError:
            return {
                "success": False,
                "error": "Pacote 'anthropic' não instalado. Execute: pip install anthropic",
                "data": None,
                "provider": "anthropic",
            }
        except Exception as e:
            error_msg = str(e)
            # Handle Anthropic-specific errors
            if "APIConnectionError" in type(e).__name__:
                error_msg = f"Erro de conexão com Anthropic API: {error_msg}"
            elif "RateLimitError" in type(e).__name__:
                error_msg = f"Rate limit excedido: {error_msg}"
            elif "APIStatusError" in type(e).__name__:
                error_msg = f"Erro da API Anthropic: {error_msg}"
            
            return {
                "success": False,
                "error": error_msg,
                "data": None,
                "provider": "anthropic",
            }


def _get_default_provider() -> AIProvider:
    """Return the provider named by AI_PROVIDER, defaulting to 'anthropic'."""
    env_provider = os.getenv("AI_PROVIDER", "anthropic").lower()
    if env_provider == "anthropic":
        return env_provider
    return "anthropic"


@dataclass
class AIService:
    """
    Service for AI analysis, built around interchangeable providers.
    
    Environment configuration:
        AI_PROVIDER=anthropic
    
    Programmatic use:
        # Default: provider from .env (AI_PROVIDER), falling back to 'anthropic'
        service = AIService()
        
        # Choosing the provider explicitly
        service = AIService(provider="anthropic")
    """
    
    provider: AIProvider = field(default_factory=_get_default_provider)
    model: str = "claude-sonnet-4-20250514"
    _provider_instance: Optional[BaseAIProvider] = field(default=None, repr=False)
    
    def __post_init__(self):
        """Create the configured provider."""
        self._create_provider()
    
    def _create_provider(self) -> None:
        """Create the configured provider instance."""
        if self.provider == "anthropic":
            self._provider_instance = AnthropicProvider(model=self.model)
        else:
            raise ValueError(f"Unknown provider: {self.provider}. Use 'anthropic'.")
    
    def set_provider(self, provider: AIProvider) -> None:
        """
        Change the provider at runtime.
        
        Args:
            provider: 'anthropic'
        """
        self.provider = provider
        self._create_provider()
    
    def get_provider(self) -> str:
        """Retorna o provider atual."""
        return self.provider
    
    def analyze(self, prompt: str) -> Dict:
        """
        Run analysis using the configured provider.
        
        Args:
            prompt: Prompt for the AI
        
        Returns:
            Dict with AI response or error
        """
        if not self._provider_instance:
            self._create_provider()
        return self._provider_instance.analyze(prompt)


def generate_comprehensive_ai_prompt(
    symbol: str,
    indicators: Dict,
    signals: Dict,
    structure_analysis: Optional[Dict] = None,
    regime_analysis: Optional[Dict] = None,
    wyckoff_analysis: Optional[Dict] = None,
    fvg_analysis: Optional[Dict] = None,
    liquidity_analysis: Optional[Dict] = None,
    volume_profile: Optional[Dict] = None,
    divergence_data: Optional[Dict] = None,
    advanced_score: Optional[Dict] = None,
    trade_suggestion: Optional[Dict] = None,
    include_memory: bool = True,
    verdict: Optional[Dict] = None,
    fundamental_data: Optional[Dict] = None,
    fundamental_scoring: Optional[Dict] = None,
    news_data: Optional[Dict] = None,
) -> str:
    """
    Generate complete prompt for AI analysis with all available data.
    
    Args:
        symbol: Stock ticker
        indicators: Dict with basic technical indicators
        signals: Dict with generated signals
        structure_analysis: Market structure analysis (HH/HL/LH/LL, BOS, CHOCH)
        regime_analysis: Market regime analysis
        wyckoff_analysis: Wyckoff analysis (phases, events)
        fvg_analysis: Fair Value Gaps analysis
        liquidity_analysis: Liquidity zones analysis
        volume_profile: Volume Profile analysis
        divergence_data: Detected divergences
        advanced_score: Advanced score with confluences
        trade_suggestion: System trade suggestion
    
    Returns:
        Prompt formatted for the AI
    """
    
    # Initialize empty dicts if None
    structure_analysis = structure_analysis or {}
    regime_analysis = regime_analysis or {}
    wyckoff_analysis = wyckoff_analysis or {}
    fvg_analysis = fvg_analysis or {}
    liquidity_analysis = liquidity_analysis or {}
    volume_profile = volume_profile or {}
    divergence_data = divergence_data or {}
    advanced_score = advanced_score or {}
    trade_suggestion = trade_suggestion or {}
    
    # === SECTION 1: BASIC CONTEXT ===
    section1 = f"""
## SEÇÃO 1: CONTEXTO BÁSICO

**Ação:** {symbol}
**Preço Atual:** R$ {indicators.get('currentPrice', 0):.2f}
**Variação 5 dias:** {indicators.get('return5d', 0):.1f}%
**Variação 20 dias:** {indicators.get('return20d', 0):.1f}%
**Distância SMA20:** {indicators.get('distSma20', 0):.1f}%
**Distância SMA50:** {indicators.get('distSma50', 0):.1f}%
**Distância SMA200:** {indicators.get('distSma200', 0):.1f}%
**Posição vs SMA200:** {'ACIMA (tendência longo prazo POSITIVA)' if indicators.get('distSma200', 0) > 0 else 'ABAIXO (tendência longo prazo NEGATIVA)'}
"""

    # === SECTION 2: MARKET STRUCTURE ===
    structure_type = structure_analysis.get("structure_type", "INDEFINIDO")
    recent_structure = structure_analysis.get("recent_structure", [])
    structure_seq = " → ".join(recent_structure[-6:]) if recent_structure else "N/A"
    bos_detected = structure_analysis.get("bos_detected", False)
    choch_detected = structure_analysis.get("choch_detected", False)
    break_direction = structure_analysis.get("break_direction", "N/A")
    break_level = structure_analysis.get("break_level", 0)
    key_levels = structure_analysis.get("key_levels", {})
    
    section2 = f"""
## SEÇÃO 2: ANÁLISE DE ESTRUTURA DE MERCADO (Smart Money Concepts)

**Tipo de Estrutura:** {structure_type}
**Sequência Recente:** {structure_seq}
**BOS Detectado:** {'SIM' if bos_detected else 'NÃO'}{f' - Direção: {break_direction} em R$ {break_level:.2f}' if bos_detected else ''}
**CHOCH Detectado:** {'SIM - POSSÍVEL REVERSÃO' if choch_detected else 'NÃO'}{f' - Direção: {break_direction}' if choch_detected else ''}
**Último Swing High:** R$ {key_levels.get('last_swing_high', 0):.2f}
**Último Swing Low:** R$ {key_levels.get('last_swing_low', 0):.2f}
**Score Modifier Estrutura:** {structure_analysis.get('score_modifier', 0)}

Interpretação:
- BULLISH = HH + HL (topos e fundos ascendentes) - favorável para compra
- BEARISH = LH + LL (topos e fundos descendentes) - desfavorável para compra
- BOS (Break of Structure) = rompimento na direção da tendência
- CHOCH (Change of Character) = primeiro sinal de reversão
"""

    # === SECTION 3: WYCKOFF ANALYSIS ===
    wyckoff_phase = wyckoff_analysis.get("phase", "INDEFINIDO")
    wyckoff_confidence = wyckoff_analysis.get("confidence", 0)
    wyckoff_events = wyckoff_analysis.get("events", [])
    trading_range = wyckoff_analysis.get("trading_range", {})
    volume_char = wyckoff_analysis.get("volume_character", {})
    
    events_text = ""
    for event in wyckoff_events:
        event_type = event.get("type", "")
        event_price = event.get("price", 0)
        event_strength = event.get("strength", "")
        events_text += f"\n  - {event_type} em R$ {event_price:.2f} ({event_strength})"
    
    if not events_text:
        events_text = "\n  - Nenhum evento Wyckoff detectado"
    
    section3 = f"""
## SEÇÃO 3: ANÁLISE WYCKOFF (Metodologia Institucional)

**Fase do Ciclo:** {wyckoff_phase} ({wyckoff_confidence:.0f}% confiança)
**Trading Range:** {f"R$ {trading_range.get('low', 0):.2f} - R$ {trading_range.get('high', 0):.2f}" if trading_range else "Não identificado"}
**Eventos Detectados:** {events_text}

**Carater do Volume:**
- Em dias de ALTA: {volume_char.get('on_rallies', 'N/A')}
- Em dias de BAIXA: {volume_char.get('on_declines', 'N/A')}
- Interpretação: {volume_char.get('interpretation', 'N/A')}

**Score Modifier Wyckoff:** {wyckoff_analysis.get('score_modifier', 0)}

Referência Wyckoff:
- ACCUMULATION: Smart Money comprando (fase de acumulação) - FAVORÁVEL
- DISTRIBUTION: Smart Money vendendo (fase de distribuição) - DESFAVORÁVEL
- MARKUP: Tendência de alta em andamento
- MARKDOWN: Tendência de baixa em andamento
- SPRING: Falso rompimento para baixo seguido de reversão - SINAL DE COMPRA
- UPTHRUST: Falso rompimento para cima seguido de reversão - SINAL DE VENDA
- SOS (Sign of Strength): Confirmação de rompimento altista
- SOW (Sign of Weakness): Confirmação de rompimento baixista
"""

    # === SECTION 4: MARKET REGIME ===
    regime_type = regime_analysis.get("type", "INDEFINIDO")
    regime_strength = regime_analysis.get("strength", "N/A")
    structure_alignment = regime_analysis.get("structure_alignment", False)
    position_modifier = regime_analysis.get("position_size_modifier", 1.0)
    
    section4 = f"""
## SEÇÃO 4: REGIME DE MERCADO

**Tipo de Regime:** {regime_type}
**Força do Regime:** {regime_strength}
**Alinhado com Estrutura:** {'SIM ✓' if structure_alignment else 'NÃO - CAUTELA'}
**Modificador de Posição:** {position_modifier:.0%}
**Score Modifier Regime:** {regime_analysis.get('score_modifier', 0)}

Interpretação:
- TRENDING_UP + BULLISH estrutura = ambiente ideal para compra
- TRENDING_DOWN + BEARISH estrutura = evitar compras
- RANGING = mercado lateral, preferir extremos do range
- VOLATILE = alta volatilidade, reduzir tamanho de posição
"""

    # === SECTION 5: FAIR VALUE GAPS ===
    unfilled_bullish = fvg_analysis.get("unfilled_bullish_count", 0)
    unfilled_bearish = fvg_analysis.get("unfilled_bearish_count", 0)
    nearest_bullish = fvg_analysis.get("nearest_bullish")
    nearest_bearish = fvg_analysis.get("nearest_bearish")
    
    section5 = f"""
## SEÇÃO 5: FAIR VALUE GAPS (Zonas de Atração de Preço)

**FVGs não preenchidos:**
- Alta (suportes): {unfilled_bullish}
- Baixa (resistências): {unfilled_bearish}

**FVG de ALTA mais próximo (possível suporte):** {f"R$ {nearest_bullish['bottom']:.2f} - R$ {nearest_bullish['top']:.2f} ({nearest_bullish.get('distance_pct', 0):.1f}% de distância)" if nearest_bullish else "Nenhum"}
**FVG de BAIXA mais próximo (possível resistência):** {f"R$ {nearest_bearish['bottom']:.2f} - R$ {nearest_bearish['top']:.2f} ({nearest_bearish.get('distance_pct', 0):.1f}% de distância)" if nearest_bearish else "Nenhum"}

**Score Modifier FVG:** {fvg_analysis.get('score_modifier', 0)}

Interpretação:
- FVG de ALTA abaixo do preço = zona de suporte (preço tende a retornar)
- FVG de BAIXA acima do preço = zona de resistência (obstáculo para alta)
"""

    # === SECTION 6: LIQUIDITY ANALYSIS ===
    zones_above = liquidity_analysis.get("zones_above", [])
    zones_below = liquidity_analysis.get("zones_below", [])
    stop_hunt = liquidity_analysis.get("stop_hunt_detected", False)
    stop_hunt_dir = liquidity_analysis.get("stop_hunt_direction", "")
    liq_risk = liquidity_analysis.get("risk_level", "BAIXO")
    risk_factors = liquidity_analysis.get("risk_factors", [])
    
    section6 = f"""
## SEÇÃO 6: ANÁLISE DE LIQUIDEZ (Stop Hunt Zones)

**Zonas de Liquidez ACIMA:** {', '.join([f'R$ {z:.2f}' for z in zones_above[:3]]) if zones_above else 'Nenhuma identificada'}
**Zonas de Liquidez ABAIXO:** {', '.join([f'R$ {z:.2f}' for z in zones_below[:3]]) if zones_below else 'Nenhuma identificada'}

**STOP HUNT Detectado:** {'SIM - ' + stop_hunt_dir if stop_hunt else 'NÃO'}
**Nível de Risco de Liquidez:** {liq_risk}

**Fatores de Risco:**
{chr(10).join(['- ' + f for f in risk_factors[:3]]) if risk_factors else '- Nenhum fator de risco identificado'}

**Score Modifier Liquidez:** {liquidity_analysis.get('score_modifier', 0)}

Interpretação:
- Stop Hunt BULLISH = oportunidade após varredura de stops de venda
- Stop Hunt BEARISH = cuidado, indica fraqueza
- Risco ALTO = preço próximo a zonas de liquidez, pode haver volatilidade
"""

    # === SECTION 7: VOLUME PROFILE ===
    poc = volume_profile.get("poc", 0)
    vah = volume_profile.get("vah", 0)
    val = volume_profile.get("val", 0)
    price_position = volume_profile.get("price_position", "INDEFINIDO")
    in_value_area = volume_profile.get("in_value_area", False)
    
    section7 = f"""
## SEÇÃO 7: VOLUME PROFILE

**POC (Point of Control):** R$ {poc:.2f}
**VAH (Value Area High):** R$ {vah:.2f}
**VAL (Value Area Low):** R$ {val:.2f}
**Posição do Preço:** {price_position}
**Dentro da Área de Valor:** {'SIM' if in_value_area else 'NÃO'}

**Score Modifier Volume Profile:** {volume_profile.get('score_modifier', 0)}

Interpretação:
- BELOW_VALUE_AREA = preço abaixo de 70% do volume, potencial retorno (FAVORÁVEL)
- LOWER_VALUE_AREA = na parte inferior da área de valor (FAVORÁVEL)
- UPPER_VALUE_AREA = na parte superior, espaço limitado para alta
- ABOVE_VALUE_AREA = acima de 70% do volume, risco de retorno ao POC
"""

    # === SECTION 8: TECHNICAL INDICATORS ===
    rsi = indicators.get('rsi', 50)
    rsi_interpretation = 'SOBRECOMPRADO (>70)' if rsi > 70 else ('SOBREVENDIDO (<30)' if rsi < 30 else 'NEUTRO')
    
    section8 = f"""
## SEÇÃO 8: INDICADORES TÉCNICOS CLÁSSICOS

### Momentum:
- RSI (14): {rsi:.1f} - {rsi_interpretation}
- MFI (14): {indicators.get('mfi', 50):.1f}
- Estocástico %K: {indicators.get('stochK', 50):.1f}
- Estocástico %D: {indicators.get('stochD', 50):.1f}

### Tendência:
- EMA 9: R$ {indicators.get('ema9', 0):.2f}
- SMA 20: R$ {indicators.get('sma20', 0):.2f}
- SMA 50: R$ {indicators.get('sma50', 0):.2f}
- SMA 200: R$ {indicators.get('sma200', 0):.2f}
- MACD: {indicators.get('macd', 0):.3f}
- MACD Sinal: {indicators.get('macdSignal', 0):.3f}
- MACD Histograma: {indicators.get('macdHistogram', 0):.3f}
- ADX: {indicators.get('adx', 20):.1f} ({'TENDÊNCIA FORTE' if indicators.get('adx', 20) > 25 else 'TENDÊNCIA FRACA/LATERAL'})
- +DI: {indicators.get('plusDI', 25):.1f}
- -DI: {indicators.get('minusDI', 25):.1f}

### Volume:
- Ratio de Volume (5d/20d): {indicators.get('volumeRatio', 1):.2f}x
- OBV Tendência: {indicators.get('obvTrend', 'NEUTRAL')}

### Volatilidade:
- ATR (14): R$ {indicators.get('atr', 0):.2f}
- Volatilidade Diária: {indicators.get('volatility', 0):.2f}%
- Bollinger Superior: R$ {indicators.get('bbUpper', 0):.2f}
- Bollinger Média: R$ {indicators.get('bbMiddle', 0):.2f}
- Bollinger Inferior: R$ {indicators.get('bbLower', 0):.2f}

### Níveis:
- Suportes: {', '.join([f'R$ {s:.2f}' for s in indicators.get('supports', [])]) or 'N/A'}
- Resistências: {', '.join([f'R$ {r:.2f}' for r in indicators.get('resistances', [])]) or 'N/A'}
"""

    # === SECTION 9: DIVERGENCES ===
    rsi_div = divergence_data.get("rsi_divergence", "NONE")
    rsi_div_strength = divergence_data.get("rsi_divergence_strength", 0)
    macd_div = divergence_data.get("macd_divergence", "NONE")
    macd_div_strength = divergence_data.get("macd_divergence_strength", 0)
    obv_div = divergence_data.get("obv_divergence", "NONE")
    
    section9 = f"""
## SEÇÃO 9: DIVERGÊNCIAS IDENTIFICADAS

**RSI:** {rsi_div}{f' (força: {rsi_div_strength:.1f})' if rsi_div != 'NONE' else ''}
**MACD:** {macd_div}{f' (força: {macd_div_strength:.1f})' if macd_div != 'NONE' else ''}
**OBV:** {obv_div}

**Score Divergências:** {divergence_data.get('score', 0)}

Interpretação:
- BULLISH = preço cai mas indicador sobe = possível reversão para ALTA
- BEARISH = preço sobe mas indicador cai = possível reversão para BAIXA
- Múltiplas divergências BEARISH = ALERTA MÁXIMO de correção
- Múltiplas divergências BULLISH = OPORTUNIDADE de compra
"""

    # === SECTION 10: CONFLUENCES AND RISKS ===
    confluence_factors = advanced_score.get("confluence_factors", [])
    risk_factors_adv = advanced_score.get("risk_factors", [])
    base_score = advanced_score.get("base_score", signals.get("score", 0))
    advanced_modifier = advanced_score.get("advanced_modifier", 0)
    final_score = advanced_score.get("final_score", base_score)
    
    # Veto information (new)
    veto_info = advanced_score.get("veto_info", {})
    veto_active = veto_info.get("veto_active", False)
    veto_critical = veto_info.get("veto_critical", False)
    veto_list = veto_info.get("vetos", [])
    critical_veto_list = veto_info.get("critical_vetos", [])

    veto_section = ""
    if veto_active:
        veto_section = f"""
### Condições de Risco Detectadas:
**Alertas ativos:** {', '.join(veto_list) if veto_list else 'N/A'}
**Alertas críticos:** {', '.join(critical_veto_list) if critical_veto_list else 'N/A'}

Estas condições foram identificadas pelo sistema de análise técnica. Considere-as na sua avaliação.
"""
    
    section10 = f"""
## SEÇÃO 10: CONFLUÊNCIAS E RISCOS

**Score Base (indicadores clássicos):** {base_score}/100
**Modificador Avançado:** {advanced_modifier:+d}
**Score Final:** {final_score}/100
{veto_section}
### Fatores de Confluência (Positivos):
{chr(10).join(confluence_factors[:5]) if confluence_factors else '- Nenhum fator de confluência identificado'}

### Fatores de Risco (Negativos):
{chr(10).join(risk_factors_adv[:5]) if risk_factors_adv else '- Nenhum fator de risco identificado'}

Contagem: {len(confluence_factors)} positivos | {len(risk_factors_adv)} negativos
"""

    # === SECTION 11: SYSTEM TRADE SUGGESTION ===
    entry_zone = trade_suggestion.get("entry_zone", [0, 0])
    targets = trade_suggestion.get("targets", [])
    stop_loss = trade_suggestion.get("stop_loss", 0)
    risk_reward = trade_suggestion.get("risk_reward", 0)
    position_size = trade_suggestion.get("position_size", "N/A")
    confidence = trade_suggestion.get("confidence", "N/A")
    action = trade_suggestion.get("action", "N/A")
    
    section11 = f"""
## SEÇÃO 11: SUGESTÃO DE TRADE DO SISTEMA

**Ação Sugerida:** {action}
**Confiança:** {confidence}
**Zona de Entrada:** R$ {entry_zone[0]:.2f} - R$ {entry_zone[1]:.2f}
**Alvos:**{chr(10).join([f'  - Alvo {i+1}: R$ {t:.2f}' for i, t in enumerate(targets[:3])]) if targets else ' N/A'}
**Stop Loss:** R$ {stop_loss:.2f}
**Risco/Recompensa:** {risk_reward:.1f}:1
**Tamanho de Posição:** {position_size}
"""

    # === SECTION 12: DETECTED SIGNALS ===
    bullish_list = "\n".join([f"- {s}" for s in signals.get("bullish_signals", [])]) or "- Nenhum"
    bearish_list = "\n".join([f"- {s}" for s in signals.get("bearish_signals", [])]) or "- Nenhum"

    # Use the system's final recommendation and score (post-adjustments)
    system_recommendation = signals.get('recommendation', 'AGUARDAR')
    system_score = signals.get('score', 0)

    section12 = f"""
## SEÇÃO 12: SINAIS IDENTIFICADOS PELO SISTEMA

### Sinais de ALTA:
{bullish_list}

### Sinais de BAIXA:
{bearish_list}

### Resultado do Sistema:
- **Recomendação:** {system_recommendation}
- **Score Final:** {system_score}/100
- Nível de Risco: {signals.get('risk_level', 'MEDIO')}
- Confiança: {signals.get('confidence', 50)}%
"""

    # === SECTION 13: SYSTEM CONCLUSION (VERDICT) ===
    verdict = verdict or {}
    verdict_section = ""
    if verdict:
        verdict_section = f"""
## SEÇÃO 13: CONCLUSÃO DO SISTEMA

O sistema técnico chegou à seguinte conclusão:

**Título:** {verdict.get('title', 'N/A')}
**Descrição:** {verdict.get('description', 'N/A')}
**Convicção:** {verdict.get('conviction', 'N/A')}
**Força da Tendência:** {verdict.get('trendStrength', 'N/A')}
**Alinhamento dos Sinais:** {verdict.get('alignmentLabel', 'N/A')}

**Principais fatores a favor:**
{chr(10).join(['- ' + d for d in verdict.get('keyDrivers', [])]) or '- Nenhum'}

**Principais riscos:**
{chr(10).join(['- ' + w for w in verdict.get('riskWarnings', [])]) or '- Nenhum'}

Estas são as conclusões do sistema automatizado. Forme sua própria avaliação com base nos dados técnicos apresentados.
"""

    # === SECTION 14: FUNDAMENTAL ANALYSIS ===
    fundamental_section = ""
    if fundamental_data:
        fd = fundamental_data
        fundamental_section = f"""
## SEÇÃO 14: ANÁLISE FUNDAMENTALISTA

**Setor:** {fd.get('sector', 'N/A')}
**Indústria:** {fd.get('industry', 'N/A')}
**Market Cap:** R$ {fd.get('market_cap', 0):,.0f} milhões

### Valuation:
- P/L (trailing): {fd.get('pe_ratio', 'N/A')}
- P/VP: {fd.get('pb_ratio', 'N/A')}
- EV/EBITDA: {fd.get('ev_ebitda', 'N/A')}
- Dividend Yield: {fd.get('dividend_yield', 'N/A')}{'%' if fd.get('dividend_yield') is not None else ''}
- Payout: {fd.get('payout_ratio', 'N/A')}{'%' if fd.get('payout_ratio') is not None else ''}

### Rentabilidade:
- ROE: {fd.get('roe', 'N/A')}{'%' if fd.get('roe') is not None else ''}
- ROA: {fd.get('roa', 'N/A')}{'%' if fd.get('roa') is not None else ''}
- Margem Líquida: {fd.get('profit_margin', 'N/A')}{'%' if fd.get('profit_margin') is not None else ''}
- Margem EBITDA: {fd.get('ebitda_margin', 'N/A')}{'%' if fd.get('ebitda_margin') is not None else ''}

### Endividamento:
- Dívida/PL: {fd.get('debt_to_equity', 'N/A')}{'%' if fd.get('debt_to_equity') is not None else ''}
- Liquidez Corrente: {fd.get('current_ratio', 'N/A')}
- Dívida Líquida: R$ {fd.get('net_debt', 'N/A')} milhões

### Crescimento:
- Receita YoY: {fd.get('revenue_growth', 'N/A')}{'%' if fd.get('revenue_growth') is not None else ''}
- Lucro YoY: {fd.get('earnings_growth', 'N/A')}{'%' if fd.get('earnings_growth') is not None else ''}
"""
        if fundamental_scoring:
            scores = fundamental_scoring.get("scores", {})
            interpretation = fundamental_scoring.get("interpretation", "N/A")
            flags = fundamental_scoring.get("flags", [])
            flag_codes = [f.get("code", "") for f in flags] if flags else []

            fundamental_section += f"""
### Scoring Fundamentalista:
- Valuation: {scores.get('valuation', 0)}/100
- Rentabilidade: {scores.get('profitability', 0)}/100
- Endividamento: {scores.get('debt', 0)}/100
- Crescimento: {scores.get('growth', 0)}/100
- **Score Total: {scores.get('total', 0)}/100**
- **Interpretação: {interpretation}**

### Flags Ativas:
{chr(10).join(['- ' + fc for fc in flag_codes]) if flag_codes else '- Nenhuma flag detectada'}
"""
    else:
        fundamental_section = """
## SEÇÃO 14: ANÁLISE FUNDAMENTALISTA

Dados fundamentalistas não disponíveis para este ativo.
"""

    # === SECTION 15: RECENT NEWS AND EVENTS ===
    news_section = ""
    if news_data and news_data.get("articles"):
        articles = news_data["articles"]
        sources = ", ".join(news_data.get("sources_used", []))
        news_items = ""
        for i, article in enumerate(articles[:8], 1):
            title = article.get("title", "")
            source = article.get("source", "")
            date = article.get("date", "")
            snippet = article.get("snippet", "")
            news_items += f"\n{i}. {title} - {source} ({date})"
            if snippet and snippet != title:
                news_items += f"\n   {snippet}"

        news_section = f"""
## SEÇÃO 15: NOTÍCIAS E EVENTOS RECENTES

**Período:** Últimos 7 dias
**Fontes consultadas:** {sources}

### Notícias mais relevantes:
{news_items}

INSTRUÇÃO: Avalie o impacto destas notícias na sua análise. Se alguma notícia contradiz
a análise técnica ou fundamentalista, ajuste sua recomendação e confiança. Mencione
notícias relevantes no campo "alertas_criticos" se houver impacto significativo.
"""
    else:
        news_section = """
## SEÇÃO 15: NOTÍCIAS E EVENTOS RECENTES

Não foram encontradas notícias recentes relevantes.
"""

    # === TASK AND RULES ===
    task_section = f"""
## TAREFA PARA ANÁLISE:

Você é um analista técnico profissional. Analise TODOS os dados acima e forneça sua avaliação independente.
Considere Smart Money Concepts, Wyckoff, indicadores clássicos, liquidez e volume profile.

## REGRAS DE ANÁLISE:

### Tom e postura:
- Apresente SUA recomendação com base nos dados técnicos
- NÃO mencione "o sistema" na sua análise — fale apenas sobre o que os indicadores e dados mostram
- Se sua conclusão for diferente da conclusão do sistema, apenas apresente a sua com a fundamentação técnica
- NÃO diga que o sistema está certo ou errado — simplesmente dê a sua visão dos dados
- Seja objetivo e direto. Fundamente cada ponto com dados concretos

### Guia de Interpretação:
- Estrutura BULLISH (HH+HL) favorece compras em pullbacks
- CHOCH bullish pode indicar reversão para alta — oportunidade
- SPRING Wyckoff com volume = forte sinal de compra
- Stop Hunt bullish = oportunidade pós-varredura de stops
- FVG de alta abaixo do preço = suporte potencial
- Preço abaixo do VAL = zona de interesse para compra
- Divergência BULLISH em RSI+MACD = oportunidade
- 3+ fatores positivos confluentes = alta convicção

### Fatores de Risco:
- Estrutura BEARISH (LH+LL) desfavorece compras imediatas
- RSI > 80 sugere cautela, mas pode subir mais em tendência forte
- DISTRIBUTION Wyckoff sugere cautela
- Divergência BEARISH indica possível correção

### Linguagem:
- Use linguagem simples e direta, como se explicasse para alguém que não é especialista
- Sempre inclua números concretos (preços, percentuais, valores de indicadores)
- Evite jargão técnico sem explicação

### Princípios:
- Busque confluência: múltiplos fatores na mesma direção
- Considere o contexto macro (SMA200, tendência de longo prazo)
- Avalie risco/retorno: o potencial de ganho justifica o risco?

### Integração Técnica + Fundamentalista:
- Score técnico ALTO + fundamentalista ALTO = alta convicção
- Score técnico ALTO + fundamentalista RUIM = cautela (pode ser value trap)
- Score técnico BAIXO + fundamentalista ALTO = possível oportunidade de longo prazo
- Flags QUALITY + UNDERVALUED reforçam compra
- Flags VALUE_TRAP ou HIGH_LEVERAGE são alertas críticos
- Considere os fundamentos ao definir o setup_trade e a confiança

### Notícias e Eventos:
- Notícias de resultados trimestrais, mudanças de gestão, processos judiciais ou mudanças regulatórias podem invalidar análise técnica
- Se uma notícia é claramente negativa (prejuízo, fraude, rebaixamento), reduza a confiança mesmo que o score técnico seja alto
- Se uma notícia é positiva (lucro recorde, upgrade, aquisição estratégica), isso reforça a compra
- Na ausência de notícias, mantenha a análise baseada nos dados técnicos e fundamentalistas

## FORMATO DE RESPOSTA:

Responda APENAS com JSON válido no seguinte formato:

{{
  "recomendacao": "COMPRA" | "VENDA" | "AGUARDAR" | "EVITAR",
  "confianca": 0-100,

  "analise_aprofundada": {{
    "estrutura_mercado": {{
      "avaliacao": "string curta",
      "importancia": "ALTA" | "MEDIA" | "BAIXA"
    }},
    "wyckoff": {{
      "fase_interpretada": "string",
      "eventos_relevantes": ["string"],
      "implicacao": "string"
    }},
    "regime": {{
      "avaliacao": "string",
      "alinhado": true | false
    }},
    "liquidez": {{
      "nivel_risco": "ALTO" | "MEDIO" | "BAIXO",
      "zonas_atencao": ["string"]
    }},
    "divergencias": {{
      "detectadas": true | false,
      "interpretacao": "string"
    }},
    "confluencias": {{
      "positivas": ["string - max 3"],
      "negativas": ["string - max 3"]
    }}
  }},

  "setup_trade": {{
    "tipo": "SWING_TRADE" | "POSITION" | "NAO_OPERAR",
    "entrada_ideal": {{"min": valor, "max": valor}},
    "entrada_agressiva": valor ou null,
    "alvo_1": {{"valor": valor, "potencial_pct": valor}},
    "alvo_2": {{"valor": valor, "potencial_pct": valor}} ou null,
    "stop_loss": {{"valor": valor, "risco_pct": valor}},
    "risco_recompensa": valor,
    "tempo_estimado": "X dias/semanas",
    "tamanho_posicao": "FULL" | "PARCIAL_75" | "PARCIAL_50" | "PARCIAL_25" | "NAO_OPERAR"
  }},

  "alertas_criticos": [
    {{"tipo": "RISCO" | "OPORTUNIDADE" | "ATENCAO", "mensagem": "string"}}
  ],

  "cenarios": {{
    "bullish": {{
      "gatilho": "string",
      "alvo": "string"
    }},
    "bearish": {{
      "gatilho": "string",
      "alvo": "string"
    }}
  }},

  "resumo_executivo": "Frase clara e informativa (max 250 caracteres)",

  "raciocinio": "Parágrafo de 3-5 frases explicando o raciocínio em linguagem simples com números concretos. Mencione indicadores específicos com valores.",
  "dados_chave": [
    {{"indicador": "RSI", "valor": "45.2", "interpretacao": "Neutro, sem sobrecompra"}},
    {{"indicador": "Estrutura", "valor": "BULLISH", "interpretacao": "Topos e fundos ascendentes"}}
  ],

  "fundamentalista": {{
    "avaliacao": "Resumo da qualidade fundamentalista em 1-2 frases",
    "pontos_fortes": ["ponto forte 1", "ponto forte 2"],
    "riscos": ["risco 1", "risco 2"],
    "alinhamento_tecnico": true | false
  }},

  "noticias_impacto": {{
    "sentimento_geral": "POSITIVO" | "NEGATIVO" | "NEUTRO" | "MISTO" | "SEM_DADOS",
    "eventos_relevantes": ["string - max 3 eventos"],
    "impacto_na_analise": "Como as notícias afetam a recomendação (1-2 frases)",
    "ajuste_confianca": 0
  }}
}}

Responda APENAS com o JSON, sem texto adicional antes ou depois.
"""

    # === SECTION 13: MEMORY (FEEDBACK LOOP) ===
    memory_section = ""
    if include_memory:
        try:
            from analysis.ai_memory import get_ai_memory_context
            regime_type = regime_analysis.get("type") if regime_analysis else None
            memory_section = get_ai_memory_context(symbol, regime=regime_type)
        except Exception as e:
            print(f"Erro ao gerar contexto de memória para {symbol}: {e}")

    # Build the complete prompt
    prompt = f"""
Você é um analista técnico sênior especialista em mercado de ações brasileiro (B3).
Sua especialidade inclui Smart Money Concepts, Metodologia Wyckoff, e análise institucional.

Analise a ação {symbol} com base nos dados técnicos abaixo e forneça sua avaliação fundamentada.

{section1}
{section2}
{section3}
{section4}
{section5}
{section6}
{section7}
{section8}
{section9}
{section10}
{section11}
{section12}
{verdict_section}
{fundamental_section}
{news_section}
{memory_section}
{task_section}
"""
    
    return prompt


# Keep original function for compatibility
def generate_ai_prompt(symbol: str, indicators: Dict, signals: Dict) -> str:
    """
    Generate basic prompt (kept for compatibility).
    For full analysis, use generate_comprehensive_ai_prompt().
    """
    return generate_comprehensive_ai_prompt(symbol, indicators, signals)


def parse_ai_response(raw_response: str) -> Optional[Dict]:
    """
    Parse the AI response to extract the JSON.
    
    Args:
        raw_response: Raw AI response
    
    Returns:
        Parsed dict or None
    """
    try:
        json_match = re.search(r'\{[\s\S]*\}', raw_response)
        if json_match:
            return json.loads(json_match.group())
        return None
    except Exception:
        return None


def validate_ai_response(response: Dict) -> Dict:
    """
    Validate and normalize the AI response.
    
    Args:
        response: Dict with parsed response
    
    Returns:
        Validated and normalized dict
    """
    # Required fields with default values
    defaults = {
        "recomendacao": "AGUARDAR",
        "confianca": 50,
        "analise_aprofundada": {},
        "setup_trade": {
            "tipo": "NAO_OPERAR",
            "entrada_ideal": {"min": 0, "max": 0},
            "entrada_agressiva": None,
            "alvo_1": None,
            "alvo_2": None,
            "stop_loss": {"valor": 0, "risco_pct": 0},
            "risco_recompensa": 0,
            "tempo_estimado": "N/A",
            "tamanho_posicao": "NAO_OPERAR"
        },
        "alertas_criticos": [],
        "cenarios": {
            "bullish": {"gatilho": "", "alvo": ""},
            "bearish": {"gatilho": "", "alvo": ""}
        },
        "resumo_executivo": "Análise não disponível",
        "raciocinio": "",
        "dados_chave": [],
        "fundamentalista": {"avaliacao": "", "pontos_fortes": [], "riscos": [], "alinhamento_tecnico": None},
        "noticias_impacto": {"sentimento_geral": "SEM_DADOS", "eventos_relevantes": [], "impacto_na_analise": "", "ajuste_confianca": 0},
    }
    
    # Merge response with defaults
    validated = {**defaults, **response}
    
    # Ensure confidence is within the valid range
    validated["confianca"] = max(0, min(100, validated.get("confianca", 50)))
    
    # Normalize recommendation
    valid_recs = ["COMPRA", "VENDA", "AGUARDAR", "EVITAR"]
    if validated.get("recomendacao") not in valid_recs:
        validated["recomendacao"] = "AGUARDAR"
    
    return validated
