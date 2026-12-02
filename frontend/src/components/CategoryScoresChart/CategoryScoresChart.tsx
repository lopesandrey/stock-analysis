"use client";

import {
  CategoryScores,
  CATEGORY_SCORE_COLORS,
  CATEGORY_LABELS,
} from "@/types/stock.types";
import type { CategoryScoresChartProps } from "./CategoryScoresChart.types";

const getBarWidth = (value: number): number => {
  return Math.abs(value);
};

export const CategoryScoresChart = (props: CategoryScoresChartProps) => {
  const { categoryScores, totalScore } = props;

  if (!categoryScores) {
    return null;
  }

  const categories = Object.entries(categoryScores) as [
    keyof CategoryScores,
    number,
  ][];

  return (
    <div
      className="bg-slate-800 rounded-xl border border-slate-700 p-4"
      data-testid="category-scores-chart"
    >
      <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
        📊 Análise por Categoria
        <span
          className={`text-xs px-2 py-1 rounded ${
            totalScore >= 70
              ? "bg-green-500/20 text-green-400"
              : totalScore >= 50
                ? "bg-yellow-500/20 text-yellow-400"
                : "bg-red-500/20 text-red-400"
          }`}
        >
          Score: {totalScore}
        </span>
      </h3>

      <div className="space-y-4">
        {categories.map(([category, value]) => {
          const color = CATEGORY_SCORE_COLORS[category];
          const label = CATEGORY_LABELS[category];
          const width = getBarWidth(value);

          return (
            <div key={category}>
              <div className="flex justify-between items-center mb-1">
                <span className="text-gray-300 text-sm font-medium">
                  {label}
                </span>
                <span
                  className={`text-sm font-mono ${
                    value > 0
                      ? "text-green-400"
                      : value < 0
                        ? "text-red-400"
                        : "text-gray-400"
                  }`}
                >
                  {value > 0 ? "+" : ""}
                  {value}
                </span>
              </div>

              <div className="relative h-3 bg-slate-700 rounded-full overflow-hidden">
                {/* Linha central */}
                <div className="absolute left-1/2 top-0 bottom-0 w-px bg-slate-500 z-10" />

                {/* Value bar */}
                {value !== 0 && (
                  <div
                    className={`absolute top-0 bottom-0 rounded-full transition-all duration-300 ${
                      value > 0 ? "bg-green-500" : "bg-red-500"
                    }`}
                    style={{
                      left: value > 0 ? "50%" : `${50 - width / 2}%`,
                      width: `${width / 2}%`,
                    }}
                  />
                )}
              </div>

              {/* Mini legenda */}
              <div className="flex justify-between text-xs text-slate-500 mt-1">
                <span>-100</span>
                <span>0</span>
                <span>+100</span>
              </div>
            </div>
          );
        })}
      </div>

      {/* Legenda explicativa */}
      <div className="mt-4 pt-4 border-t border-slate-700">
        <div className="grid grid-cols-2 gap-2 text-xs text-slate-400">
          <div className="flex items-center gap-2">
            <div className="w-3 h-3 rounded bg-green-500" />
            <span>Sinal positivo</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-3 h-3 rounded bg-red-500" />
            <span>Sinal negativo</span>
          </div>
        </div>
      </div>
    </div>
  );
};
