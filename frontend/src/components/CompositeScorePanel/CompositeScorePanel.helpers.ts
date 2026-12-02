import { FLAG_DESCRIPTIONS, POSITIVE_FLAGS } from "./CompositeScorePanel.constants";
import type { FlagInfo } from "./CompositeScorePanel.types";

export const getScoreColor = (score: number): string => {
  if (score >= 65) return "text-emerald-400";
  if (score >= 55) return "text-emerald-300";
  if (score >= 45) return "text-yellow-400";
  if (score >= 38) return "text-orange-400";
  return "text-red-400";
};

export const getScoreBarColor = (score: number): string => {
  if (score >= 65) return "bg-emerald-500";
  if (score >= 55) return "bg-emerald-400";
  if (score >= 45) return "bg-yellow-500";
  if (score >= 38) return "bg-orange-500";
  return "bg-red-500";
};

export const getFlagStyle = (flag: string): string => {
  const code = flag.split(":")[0].trim();
  if (POSITIVE_FLAGS.includes(code)) {
    return "bg-emerald-500/10 text-emerald-400 border-emerald-500/30";
  }
  return "bg-red-500/10 text-red-400 border-red-500/30";
};

export const getFlagInfo = (flag: string): FlagInfo | undefined => {
  const code = flag.split(":")[0].trim();
  return FLAG_DESCRIPTIONS[code];
};

export const getWeightsTooltip = (fundWeight: number): string =>
  `O peso entre técnico e fundamentalista varia por timeframe. Em gráficos de 15min, a técnica pesa mais (90%). No diário, os fundamentos ganham mais relevância (${fundWeight}%).`;
