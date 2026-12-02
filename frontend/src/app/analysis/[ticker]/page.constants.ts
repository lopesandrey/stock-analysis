import type { Recommendation, RiskLevel, Trend } from "./page.types";

export const RECOMMENDATION_STYLES: Record<Recommendation, string> = {
  COMPRA: "bg-emerald-600 text-white",
  VENDA: "bg-red-600 text-white",
  AGUARDAR: "bg-yellow-600 text-white",
  EVITAR: "bg-orange-600 text-white",
};

export const RECOMMENDATION_DISPLAY: Record<
  Recommendation,
  { icon: string; text: string; description: string }
> = {
  COMPRA: {
    icon: "✅",
    text: "SINAL POSITIVO",
    description: "Indicadores favoráveis. Possível oportunidade de entrada.",
  },
  VENDA: {
    icon: "⛔",
    text: "SINAL NEGATIVO",
    description: "Indicadores desfavoráveis. Alto risco de correção.",
  },
  AGUARDAR: {
    icon: "⏳",
    text: "AGUARDAR",
    description: "Melhor aguardar um ponto de entrada mais favorável.",
  },
  EVITAR: {
    icon: "🚫",
    text: "EVITAR",
    description: "Condições desfavoráveis. Melhor evitar esta operação.",
  },
};

export const RECOMMENDATION_GRADIENT: Record<Recommendation, string> = {
  COMPRA:
    "bg-gradient-to-r from-emerald-900/50 to-emerald-800/30 border border-emerald-600/30",
  VENDA:
    "bg-gradient-to-r from-red-900/50 to-red-800/30 border border-red-600/30",
  AGUARDAR:
    "bg-gradient-to-r from-yellow-900/50 to-yellow-800/30 border border-yellow-600/30",
  EVITAR:
    "bg-gradient-to-r from-orange-900/50 to-orange-800/30 border border-orange-600/30",
};

export const RECOMMENDATION_ICON_STYLE: Record<Recommendation, string> = {
  COMPRA: "bg-emerald-500/20 text-emerald-400",
  VENDA: "bg-red-500/20 text-red-400",
  AGUARDAR: "bg-yellow-500/20 text-yellow-400",
  EVITAR: "bg-orange-500/20 text-orange-400",
};

export const RECOMMENDATION_TEXT_COLOR: Record<Recommendation, string> = {
  COMPRA: "text-emerald-400",
  VENDA: "text-red-400",
  AGUARDAR: "text-yellow-400",
  EVITAR: "text-orange-400",
};

export const RISK_BADGE_STYLES: Record<RiskLevel, string> = {
  BAIXO: "bg-emerald-500/20 text-emerald-400 border-emerald-500/30",
  MÉDIO: "bg-yellow-500/20 text-yellow-400 border-yellow-500/30",
  MEDIO: "bg-yellow-500/20 text-yellow-400 border-yellow-500/30",
  ALTO: "bg-red-500/20 text-red-400 border-red-500/30",
  CRÍTICO: "bg-red-700/30 text-red-300 border-red-600/40",
};

export const TREND_COLORS: Record<Trend, string> = {
  ALTA: "text-emerald-400",
  BAIXA: "text-red-400",
  LATERAL: "text-yellow-400",
};

export const DEFAULT_RISK_STYLE =
  "bg-yellow-500/20 text-yellow-400 border-yellow-500/30";

export const ALIGNMENT_STYLES = {
  ALIGNED:        { dot: "bg-emerald-400", text: "text-emerald-400" },
  MOSTLY_ALIGNED: { dot: "bg-emerald-400", text: "text-emerald-300" },
  DIVERGENT:      { dot: "bg-yellow-400",  text: "text-yellow-400" },
  CONFLICTING:    { dot: "bg-red-400",     text: "text-red-400" },
} as const;

export const SEVERITY_STYLES: Record<
  string,
  { gradient: string; text: string; icon: string; border: string; bar: string }
> = {
  POSITIVE: {
    gradient: "bg-gradient-to-r from-emerald-900/50 to-emerald-800/30",
    text: "text-emerald-400",
    icon: "⬆",
    border: "border-emerald-600/30",
    bar: "bg-emerald-500",
  },
  WARNING: {
    gradient: "bg-gradient-to-r from-yellow-900/50 to-yellow-800/30",
    text: "text-yellow-400",
    icon: "⚠",
    border: "border-yellow-600/30",
    bar: "bg-yellow-500",
  },
  CRITICAL: {
    gradient: "bg-gradient-to-r from-red-900/50 to-red-800/30",
    text: "text-red-400",
    icon: "⬇",
    border: "border-red-600/30",
    bar: "bg-red-500",
  },
  NEUTRAL: {
    gradient: "bg-gradient-to-r from-blue-900/50 to-blue-800/30",
    text: "text-blue-400",
    icon: "➡",
    border: "border-blue-600/30",
    bar: "bg-blue-500",
  },
};
