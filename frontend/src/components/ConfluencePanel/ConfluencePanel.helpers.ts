import { DIRECTION_STYLES } from "./ConfluencePanel.constants";
import type { DirectionStyle } from "./ConfluencePanel.types";

export const getDirectionStyle = (direction: string): DirectionStyle =>
  DIRECTION_STYLES[direction] ?? DIRECTION_STYLES.MIXED;

export const getBullishPercentage = (
  bullish: number,
  bearish: number,
): number => {
  const total = bullish + bearish;
  return total > 0 ? (bullish / total) * 100 : 50;
};

export const getModifierColor = (score: number): string => {
  if (score > 0) return "text-emerald-400 font-semibold";
  if (score < 0) return "text-red-400 font-semibold";
  return "text-slate-400";
};

export const formatModifier = (score: number): string =>
  `${score > 0 ? "+" : ""}${score}`;
