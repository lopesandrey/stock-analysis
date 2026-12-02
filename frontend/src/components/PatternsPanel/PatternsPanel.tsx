"use client";

import { Tooltip } from "@/components/ui/Tooltip";
import { getStrengthStyle, getPatternLabel } from "./PatternsPanel.helpers";
import type { PatternsPanelProps } from "./PatternsPanel.types";

export const PatternsPanel = ({ data }: PatternsPanelProps) => {
  if (data.patterns.length === 0) return null;

  return (
    <section className="bg-slate-800 rounded-xl border border-slate-700 p-4">
      <div className="flex items-center justify-between mb-3">
        <Tooltip content="Padrões históricos detectados no backtesting. Mostra win rate de situações similares à atual.">
          <h3 className="text-md font-semibold text-white">
            Padroes Historicos
          </h3>
        </Tooltip>
        {data.has_strong_pattern && (
          <span className="px-2 py-0.5 rounded text-[10px] font-medium text-emerald-400 bg-emerald-500/10 border border-emerald-500/30">
            Padrao forte detectado
          </span>
        )}
      </div>

      <div className="space-y-2">
        {data.patterns.map((pattern, i) => {
          const style = getStrengthStyle(pattern.strength);
          return (
            <div
              key={i}
              className="flex items-center justify-between text-xs py-1.5 border-b border-slate-700/50 last:border-0"
            >
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2">
                  <span className={`px-1.5 py-0.5 rounded text-[10px] ${style.bg} ${style.color}`}>
                    {getPatternLabel(pattern.type)}
                  </span>
                  <span className={`text-[10px] ${style.color}`}>
                    {style.label}
                  </span>
                </div>
                <p className="text-slate-400 mt-0.5 truncate">
                  {pattern.description}
                </p>
              </div>
              <div className="text-right ml-3 flex-shrink-0">
                <div className={pattern.win_rate > 55 ? "text-emerald-400" : "text-red-400"}>
                  {pattern.win_rate}%
                </div>
                <div className="text-slate-500 text-[10px]">
                  {pattern.sample_size} amostras
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {data.confidence_adjustment !== 0 && (
        <div className="mt-3 pt-2 border-t border-slate-700 flex items-center justify-between text-xs">
          <span className="text-slate-400">Ajuste de confianca</span>
          <span
            className={
              data.confidence_adjustment > 0
                ? "text-emerald-400 font-semibold"
                : "text-red-400 font-semibold"
            }
          >
            {data.confidence_adjustment > 0 ? "+" : ""}
            {data.confidence_adjustment}
          </span>
        </div>
      )}
    </section>
  );
};
