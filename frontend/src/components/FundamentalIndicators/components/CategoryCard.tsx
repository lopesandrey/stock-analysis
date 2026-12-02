/**
 * CategoryCard - Indicator category card
 */

import { ReactNode } from "react";
import { getScoreColor, getScoreBgColor } from "@/types/fundamental.types";

type CategoryCardProps = {
  title: string;
  icon: ReactNode;
  score: number;
  description: string;
  children: ReactNode;
};

export const CategoryCard = ({
  title,
  icon,
  score,
  description,
  children,
}: CategoryCardProps) => {
  const color = getScoreColor(score);
  const bgColor = getScoreBgColor(score);

  return (
    <div className="bg-gray-800/50 rounded-xl border border-gray-700/50 overflow-hidden">
      {/* Header */}
      <div className={`px-4 py-3 ${bgColor} border-b border-gray-700/50`}>
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            {icon}
            <span className="font-semibold text-white">{title}</span>
          </div>
          <div className={`font-bold ${color} text-lg`}>{score}/100</div>
        </div>
        <p className="text-gray-400 text-xs mt-1">{description}</p>
      </div>

      {/* Content */}
      <div className="px-4 py-2">{children}</div>
    </div>
  );
};
