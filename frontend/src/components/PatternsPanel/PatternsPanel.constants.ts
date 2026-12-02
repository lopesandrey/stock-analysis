export const PATTERN_TYPE_LABELS: Record<string, string> = {
  SCORE_RANGE: "Faixa de Score",
  REGIME: "Regime",
  REGIME_STRUCTURE: "Regime + Estrutura",
  CONFLUENCE: "Confluência",
  TICKER: "Ticker",
};

export const STRENGTH_STYLES: Record<
  string,
  { label: string; color: string; bg: string }
> = {
  FORTE: {
    label: "Forte",
    color: "text-emerald-400",
    bg: "bg-emerald-500/10",
  },
  MODERADO: {
    label: "Moderado",
    color: "text-blue-400",
    bg: "bg-blue-500/10",
  },
  FRACO: {
    label: "Fraco",
    color: "text-red-400",
    bg: "bg-red-500/10",
  },
};
