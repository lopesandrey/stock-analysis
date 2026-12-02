export const ALIGNMENT_STYLES: Record<
  string,
  { label: string; color: string; bg: string }
> = {
  FORTE: {
    label: "Forte",
    color: "text-emerald-400",
    bg: "bg-emerald-500/10 border-emerald-500/30",
  },
  MODERADO: {
    label: "Moderado",
    color: "text-blue-400",
    bg: "bg-blue-500/10 border-blue-500/30",
  },
  NEUTRO: {
    label: "Neutro",
    color: "text-slate-400",
    bg: "bg-slate-500/10 border-slate-500/30",
  },
  DIVERGENTE: {
    label: "Divergente",
    color: "text-red-400",
    bg: "bg-red-500/10 border-red-500/30",
  },
  LIMITADO: {
    label: "Limitado",
    color: "text-yellow-400",
    bg: "bg-yellow-500/10 border-yellow-500/30",
  },
  INDISPONIVEL: {
    label: "Indisponivel",
    color: "text-slate-500",
    bg: "bg-slate-500/10 border-slate-500/30",
  },
};

export const DIRECTION_ICONS: Record<string, { icon: string; color: string }> = {
  BULLISH: { icon: "▲", color: "text-emerald-400" },
  BEARISH: { icon: "▼", color: "text-red-400" },
  NEUTRAL: { icon: "●", color: "text-slate-400" },
  MIXED: { icon: "◆", color: "text-yellow-400" },
  UNKNOWN: { icon: "-", color: "text-slate-500" },
};
