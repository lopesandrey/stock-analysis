import type { DirectionStyle } from "./ConfluencePanel.types";

export const DIRECTION_STYLES: Record<string, DirectionStyle> = {
  BULLISH: {
    bg: "bg-emerald-500/10 border-emerald-500/30",
    text: "text-emerald-400",
    label: "Alta",
    icon: "🟢",
  },
  BEARISH: {
    bg: "bg-red-500/10 border-red-500/30",
    text: "text-red-400",
    label: "Baixa",
    icon: "🔴",
  },
  MIXED: {
    bg: "bg-yellow-500/10 border-yellow-500/30",
    text: "text-yellow-400",
    label: "Misto",
    icon: "🟡",
  },
  NEUTRAL: {
    bg: "bg-slate-500/10 border-slate-500/30",
    text: "text-slate-400",
    label: "Neutro",
    icon: "⚪",
  },
};

export const STRENGTH_LABELS: Record<string, string> = {
  FORTE: "Forte",
  MODERADO: "Moderado",
  FRACO: "Fraco",
};

export const TOOLTIPS = {
  title:
    "Mede quantos indicadores apontam na mesma direção. Quando a maioria concorda (ex: 7/10 bullish), o sinal é mais confiável.",
  modifier:
    "Bônus ou penalidade aplicado ao score final baseado na confluência. Varia de -15 a +15.",
} as const;
