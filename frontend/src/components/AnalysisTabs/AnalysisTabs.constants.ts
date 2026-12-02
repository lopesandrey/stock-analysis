import { ThumbsUp, ThumbsDown, Pause, AlertTriangle } from "lucide-react";
import type { Recommendation } from "@/app/analysis/[ticker]/page.types";

export const RECOMMENDATION_ICONS: Record<
  Recommendation,
  React.ComponentType<{ className?: string }>
> = {
  COMPRA: ThumbsUp,
  VENDA: ThumbsDown,
  AGUARDAR: Pause,
  EVITAR: AlertTriangle,
};

export const POSITION_SIZE_LABELS: Record<string, string> = {
  FULL: "100% (Posição Completa)",
  PARCIAL_75: "75% (Posição Parcial)",
  PARCIAL_50: "50% (Meia Posição)",
  PARCIAL_25: "25% (Posição Mínima)",
  NAO_OPERAR: "Não Operar",
};

export const TRADE_TYPE_LABELS: Record<string, string> = {
  SWING_TRADE: "Swing Trade",
  POSITION: "Position Trade",
  NAO_OPERAR: "Não Operar",
};

export const CONCEPT_EXPLANATIONS: Record<string, string> = {
  // Wyckoff e Smart Money
  WYCKOFF:
    "Método que analisa o comportamento de grandes investidores (Smart Money) através de fases de acumulação e distribuição",
  ACCUMULATION:
    "Grandes investidores estão comprando discretamente - momento de observar para entrada",
  DISTRIBUTION:
    "Grandes investidores estão vendendo - momento de cautela ou saída",
  MARKUP: "Fase de alta após acumulação - bom momento para estar posicionado",
  MARKDOWN: "Fase de queda após distribuição - evitar compras",

  // Market Structure
  BULLISH: "Tendência de alta - topos e fundos ascendentes (preços subindo)",
  BEARISH: "Tendência de baixa - topos e fundos descendentes (preços caindo)",
  RANGING:
    "Mercado lateral - sem tendência definida, preços oscilando em faixa",
  HH: "Higher High - Topo mais alto que o anterior (sinal de alta)",
  HL: "Higher Low - Fundo mais alto que o anterior (sinal de alta)",
  LH: "Lower High - Topo mais baixo que o anterior (sinal de baixa)",
  LL: "Lower Low - Fundo mais baixo que o anterior (sinal de baixa)",
  BOS: "Break of Structure - Rompimento de estrutura, confirma continuação da tendência",
  CHOCH: "Change of Character - Mudança de caráter, sinal de possível reversão",

  // Volume Profile e Liquidez
  FVG: "Fair Value Gap - Zona de desequilíbrio de preços onde o mercado tende a retornar",
  POC: "Point of Control - Nível de preço com maior volume negociado (suporte/resistência forte)",
  VAH: "Value Area High - Limite superior da área de valor (resistência)",
  VAL: "Value Area Low - Limite inferior da área de valor (suporte)",
  STOP_HUNT:
    "Movimento para acionar stops de traders antes de reverter - oportunidade após a varredura",

  // Technical Indicators
  DIVERGENCIA:
    "Quando preço e indicador apontam direções opostas - sinal de reversão",
  RSI: "Índice de Força Relativa - mede se ativo está sobrecomprado (>70) ou sobrevendido (<30)",
  MACD: "Convergência/Divergência de Médias - indica força e direção da tendência",

  // Trade Setup
  RR: "Risco/Recompensa - quanto você pode ganhar para cada R$1 arriscado. R/R 2:1 = ganhar R$2 para cada R$1 arriscado",
  ENTRADA:
    "Faixa de preço ideal para comprar a ação, baseada em suportes técnicos",
  STOP_LOSS:
    "Preço onde você deve vender para limitar perdas caso o trade não funcione",
  ALVO: "Preço objetivo de venda para realizar lucro",
  TAMANHO_POSICAO: "Quanto do seu capital alocar neste trade baseado no risco",

  // Market Regimes
  TRENDING_UP: "Mercado em tendência de alta clara - favorece compras",
  TRENDING_DOWN:
    "Mercado em tendência de baixa clara - favorece vendas ou espera",
  RANGE_BOUND: "Mercado consolidando em faixa - aguardar rompimento",

  // Confluences
  CONFLUENCIA:
    "Quando múltiplos indicadores apontam a mesma direção - aumenta probabilidade de acerto",

  // Trade Types
  SWING_TRADE: "Operação de alguns dias a semanas, buscando movimentos maiores",
  POSITION: "Operação de semanas a meses, seguindo tendências maiores",
};
