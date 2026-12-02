/**
 * Helper functions for SimpleAnalysisContent
 * Responsible for analyzing indicators and generating insights
 */

export type TrafficLightStatus = "positive" | "neutral" | "negative";

export type AnalysisResult = {
  status: TrafficLightStatus;
  label: string;
  description: string;
};

export type TrafficLightDisplay = {
  emoji: string;
  color: string;
};

/**
 * Generates an explanatory phrase based on score and recommendation
 */
export const generateSummaryPhrase = (score: number): string => {
  if (score >= 75) {
    return "Excelente pontuação técnica! Múltiplos indicadores favoráveis sugerem forte potencial de valorização.";
  }
  if (score >= 65) {
    return "Boa pontuação técnica. Indicadores de momentum e tendência favoráveis para entrada.";
  }
  if (score >= 55) {
    return "Pontuação positiva. Maioria dos indicadores favoráveis, bom momento para entrada com cautela.";
  }
  if (score >= 45) {
    return "Pontuação neutra. Indicadores mistos sugerem aguardar melhor momento para entrada.";
  }
  if (score >= 38) {
    return "Pontuação abaixo da média. Alguns indicadores negativos pedem cautela.";
  }
  return "Pontuação baixa. Múltiplos sinais negativos. Considere evitar ou aguardar reversão.";
};

/**
 * Gets traffic light display (emoji and color) for a status
 */
export const getTrafficLight = (
  status: TrafficLightStatus,
): TrafficLightDisplay => {
  const mapping: Record<TrafficLightStatus, TrafficLightDisplay> = {
    positive: { emoji: "🟢", color: "text-emerald-400" },
    neutral: { emoji: "🟡", color: "text-yellow-400" },
    negative: { emoji: "🔴", color: "text-red-400" },
  };
  return mapping[status];
};

/**
 * Analyzes trend based on price position relative to moving averages
 */
export const analyzeTrend = (
  trend: string,
  price: number,
  sma20: number,
  sma50: number,
): AnalysisResult => {
  if (trend === "ALTA" && price > sma20 && price > sma50) {
    return {
      status: "positive",
      label: "ALTA",
      description: "Forte - acima das médias",
    };
  }
  if (trend === "ALTA") {
    return { status: "positive", label: "ALTA", description: "Moderada" };
  }
  if (trend === "BAIXA" && price < sma20 && price < sma50) {
    return {
      status: "negative",
      label: "BAIXA",
      description: "Forte - abaixo das médias",
    };
  }
  if (trend === "BAIXA") {
    return { status: "negative", label: "BAIXA", description: "Moderada" };
  }
  return { status: "neutral", label: "LATERAL", description: "Indefinida" };
};

/**
 * Analyzes momentum based on RSI value
 */
export const analyzeMomentum = (rsi: number): AnalysisResult => {
  if (rsi < 30) {
    return {
      status: "positive",
      label: "Sobrevendido",
      description: `RSI ${rsi.toFixed(0)} - zona de compra`,
    };
  }
  if (rsi > 70) {
    return {
      status: "negative",
      label: "Sobrecomprado",
      description: `RSI ${rsi.toFixed(0)} - zona de venda`,
    };
  }
  if (rsi >= 45 && rsi <= 55) {
    return {
      status: "neutral",
      label: "Neutro",
      description: `RSI ${rsi.toFixed(0)} - zona neutra`,
    };
  }
  if (rsi > 55) {
    return {
      status: "positive",
      label: "Positivo",
      description: `RSI ${rsi.toFixed(0)} - momentum altista`,
    };
  }
  return {
    status: "negative",
    label: "Fraco",
    description: `RSI ${rsi.toFixed(0)} - momentum baixista`,
  };
};

/**
 * Analyzes volume based on category score (0-100)
 */
export const analyzeVolume = (volumeScore: number): AnalysisResult => {
  if (volumeScore >= 70) {
    return {
      status: "positive",
      label: "Alto",
      description: "Volume acima da média",
    };
  }
  if (volumeScore < 40) {
    return {
      status: "negative",
      label: "Baixo",
      description: "Volume abaixo da média",
    };
  }
  return { status: "neutral", label: "Normal", description: "Volume na média" };
};

/**
 * Analyzes volatility based on category score (0-100)
 * Higher score = controlled volatility (favorable for swing)
 */
export const analyzeVolatility = (volatilityScore: number): AnalysisResult => {
  if (volatilityScore >= 70) {
    return {
      status: "positive",
      label: "Baixa",
      description: "Favorável para swing",
    };
  }
  if (volatilityScore < 40) {
    return { status: "negative", label: "Alta", description: "Risco elevado" };
  }
  return {
    status: "neutral",
    label: "Moderada",
    description: "Normal para o ativo",
  };
};

/**
 * Calculates percentage change from current price
 */
export const calculatePercentChange = (
  target: number,
  currentPrice: number,
): number => {
  if (target <= 0 || currentPrice <= 0) return 0;
  return ((target - currentPrice) / currentPrice) * 100;
};

/**
 * Gets risk/reward classification
 */
export const getRiskRewardClassification = (
  riskReward: number,
): { color: string; label: string } => {
  if (riskReward >= 2) {
    return { color: "text-emerald-400", label: "(Favorável)" };
  }
  if (riskReward >= 1.5) {
    return { color: "text-yellow-400", label: "(Aceitável)" };
  }
  return { color: "text-red-400", label: "(Desfavorável)" };
};
