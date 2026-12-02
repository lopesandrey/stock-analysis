/**
 * ScoreBadge - Score badge per category
 */

import { getScoreColor, getScoreBgColor } from "@/types/fundamental.types";

type ScoreBadgeProps = {
  score: number;
  label: string;
};

export const ScoreBadge = ({ score, label }: ScoreBadgeProps) => {
  const color = getScoreColor(score);
  const bgColor = getScoreBgColor(score);

  return (
    <div className={`flex items-center gap-2 px-3 py-1 rounded-lg ${bgColor}`}>
      <span className={`font-bold ${color}`}>{score}</span>
      <span className="text-gray-400 text-sm">/100</span>
      <span className="text-gray-300 text-xs">{label}</span>
    </div>
  );
};
