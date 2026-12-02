import { STRENGTH_STYLES, PATTERN_TYPE_LABELS } from "./PatternsPanel.constants";

export const getStrengthStyle = (strength: string) =>
  STRENGTH_STYLES[strength] ?? STRENGTH_STYLES.FRACO;

export const getPatternLabel = (type: string) =>
  PATTERN_TYPE_LABELS[type] ?? type;
