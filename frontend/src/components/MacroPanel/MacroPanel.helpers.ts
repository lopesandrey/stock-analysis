import { REGIME_STYLES } from "./MacroPanel.constants";

export const getRegimeStyle = (regime: string) =>
  REGIME_STYLES[regime] ?? REGIME_STYLES.UNKNOWN;

export const formatChange = (val: number | null): string => {
  if (val == null) return "-";
  return `${val > 0 ? "+" : ""}${val}%`;
};

export const getChangeColor = (val: number | null): string => {
  if (val == null) return "text-slate-500";
  return val > 0 ? "text-emerald-400" : val < 0 ? "text-red-400" : "text-slate-400";
};

export const getModifierColor = (score: number): string => {
  if (score > 0) return "text-emerald-400 font-semibold";
  if (score < 0) return "text-red-400 font-semibold";
  return "text-slate-400";
};
