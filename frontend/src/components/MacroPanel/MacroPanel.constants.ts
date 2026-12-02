export const REGIME_STYLES: Record<
  string,
  { label: string; color: string; bg: string }
> = {
  BULLISH: {
    label: "Alta",
    color: "text-emerald-400",
    bg: "bg-emerald-500/10 border-emerald-500/30",
  },
  BEARISH: {
    label: "Baixa",
    color: "text-red-400",
    bg: "bg-red-500/10 border-red-500/30",
  },
  RANGING: {
    label: "Lateral",
    color: "text-yellow-400",
    bg: "bg-yellow-500/10 border-yellow-500/30",
  },
  RISING: {
    label: "Subindo",
    color: "text-red-400",
    bg: "bg-red-500/10 border-red-500/30",
  },
  FALLING: {
    label: "Caindo",
    color: "text-emerald-400",
    bg: "bg-emerald-500/10 border-emerald-500/30",
  },
  STABLE: {
    label: "Estavel",
    color: "text-slate-400",
    bg: "bg-slate-500/10 border-slate-500/30",
  },
  UNKNOWN: {
    label: "N/A",
    color: "text-slate-500",
    bg: "bg-slate-500/10 border-slate-500/30",
  },
};
