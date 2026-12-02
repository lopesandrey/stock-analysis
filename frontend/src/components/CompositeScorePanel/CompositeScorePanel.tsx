"use client";

import { Tooltip } from "@/components/ui/Tooltip";
import { TOOLTIPS } from "./CompositeScorePanel.constants";
import {
  getScoreColor,
  getScoreBarColor,
  getFlagStyle,
  getFlagInfo,
  getWeightsTooltip,
} from "./CompositeScorePanel.helpers";
import type { CompositeScorePanelProps } from "./CompositeScorePanel.types";

export const CompositeScorePanel = ({ data }: CompositeScorePanelProps) => {
  const techWeight = Math.round(data.technicalWeight * 100);
  const fundWeight = Math.round(data.fundamentalWeight * 100);

  return (
    <section className="bg-slate-800 rounded-xl border border-slate-700 p-4">
      <Tooltip content={TOOLTIPS.title}>
        <h3 className="text-md font-semibold text-white mb-3">
          Score Composto
        </h3>
      </Tooltip>

      {/* Score principal */}
      <div className="text-center mb-4">
        <div
          className={`text-4xl font-bold ${getScoreColor(data.compositeScore)}`}
        >
          {data.compositeScore}
        </div>
        <Tooltip content={getWeightsTooltip(fundWeight)}>
          <p className="text-xs text-slate-500 mt-1">
            Técnico ({techWeight}%) + Fundamentalista ({fundWeight}%)
          </p>
        </Tooltip>
      </div>

      {/* Barras individuais */}
      <div className="space-y-3">
        <div>
          <div className="flex justify-between text-xs mb-1">
            <Tooltip content={TOOLTIPS.technicalLabel} showIcon={false}>
              <span className="text-slate-400">Técnico</span>
            </Tooltip>
            <span className={getScoreColor(data.technicalScore)}>
              {data.technicalScore}
            </span>
          </div>
          <div className="h-2 bg-slate-700 rounded-full overflow-hidden">
            <div
              className={`h-full rounded-full transition-all ${getScoreBarColor(data.technicalScore)}`}
              style={{ width: `${data.technicalScore}%` }}
            />
          </div>
        </div>

        {data.hasFundamental && data.fundamentalScore !== null && (
          <div>
            <div className="flex justify-between text-xs mb-1">
              <Tooltip content={TOOLTIPS.fundamentalLabel} showIcon={false}>
                <span className="text-slate-400">Fundamentalista</span>
              </Tooltip>
              <span className={getScoreColor(data.fundamentalScore)}>
                {data.fundamentalScore}
              </span>
            </div>
            <div className="h-2 bg-slate-700 rounded-full overflow-hidden">
              <div
                className={`h-full rounded-full transition-all ${getScoreBarColor(data.fundamentalScore)}`}
                style={{ width: `${data.fundamentalScore}%` }}
              />
            </div>
          </div>
        )}
      </div>

      {/* Flags aplicadas */}
      {data.flagsApplied && data.flagsApplied.length > 0 && (
        <div className="mt-3 pt-3 border-t border-slate-700">
          <Tooltip content={TOOLTIPS.flagsSection}>
            <p className="text-xs text-slate-500 mb-2">Flags aplicadas</p>
          </Tooltip>
          <div className="flex flex-wrap gap-1">
            {data.flagsApplied.map((flag, i) => {
              const info = getFlagInfo(flag);
              const badge = (
                <span
                  className={`px-2 py-0.5 rounded text-xs border ${getFlagStyle(flag)}`}
                >
                  {flag}
                </span>
              );

              if (info) {
                return (
                  <Tooltip
                    key={i}
                    content={`${info.label}: ${info.description}`}
                    showIcon={false}
                  >
                    {badge}
                  </Tooltip>
                );
              }
              return <span key={i}>{badge}</span>;
            })}
          </div>
          <Tooltip content={TOOLTIPS.modifier}>
            <p className="text-xs text-slate-500 mt-1">
              Modificador: {data.flagModifier > 0 ? "+" : ""}
              {data.flagModifier}
            </p>
          </Tooltip>
        </div>
      )}

      {!data.hasFundamental && (
        <Tooltip content={TOOLTIPS.noFundamental}>
          <p className="text-xs text-slate-500 mt-3 italic">
            Dados fundamentalistas indisponíveis
          </p>
        </Tooltip>
      )}
    </section>
  );
};
