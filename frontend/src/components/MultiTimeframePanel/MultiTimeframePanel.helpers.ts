import { ALIGNMENT_STYLES, DIRECTION_ICONS } from "./MultiTimeframePanel.constants";

export const getAlignmentStyle = (level: string) =>
  ALIGNMENT_STYLES[level] ?? ALIGNMENT_STYLES.INDISPONIVEL;

export const getDirectionIcon = (direction: string | null) =>
  DIRECTION_ICONS[direction ?? "UNKNOWN"] ?? DIRECTION_ICONS.UNKNOWN;

export const getScoreColor = (score: number | null): string => {
  if (score == null) return "text-slate-500";
  if (score >= 65) return "text-emerald-400";
  if (score >= 50) return "text-blue-400";
  if (score >= 38) return "text-yellow-400";
  return "text-red-400";
};

export const formatAlignmentScore = (score: number): string =>
  `${score > 0 ? "+" : ""}${score}`;
