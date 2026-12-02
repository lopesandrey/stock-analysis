"use client";

import { Tooltip } from "@/components/ui/Tooltip";
import { STRENGTH_LABELS, TOOLTIPS } from "./ConfluencePanel.constants";
import {
  getDirectionStyle,
  getBullishPercentage,
  getModifierColor,
  formatModifier,
} from "./ConfluencePanel.helpers";
import type { ConfluencePanelProps } from "./ConfluencePanel.types";

export const ConfluencePanel = ({ data }: ConfluencePanelProps) => {
  const directionStyle = getDirectionStyle(data.direction);
  const bullishPct = getBullishPercentage(
    data.bullish_votes,
    data.bearish_votes,
  );

  return (
    <section className="bg-slate-800 rounded-xl border border-slate-700 p-4">
      <div className="flex items-center justify-between mb-3">
        <Tooltip content={TOOLTIPS.title}>
          <h3 className="text-md font-semibold text-white">
            Confluência de Sinais
          </h3>
        </Tooltip>
        <span
          className={`px-2 py-1 rounded-lg text-xs font-medium border ${directionStyle.bg} ${directionStyle.text}`}
        >
          {directionStyle.icon} {directionStyle.label} (
          {STRENGTH_LABELS[data.strength] ?? data.strength})
        </span>
      </div>

      {/* Confluence bar */}
      <div className="mb-3">
        <div className="flex justify-between text-xs text-slate-400 mb-1">
          <span>{data.bullish_votes} alta</span>
          <span>{data.neutral_votes} neutro</span>
          <span>{data.bearish_votes} baixa</span>
        </div>
        <div className="h-3 bg-slate-700 rounded-full overflow-hidden flex">
          <div
            className="bg-emerald-500 transition-all"
            style={{ width: `${bullishPct}%` }}
          />
          <div
            className="bg-red-500 transition-all"
            style={{ width: `${100 - bullishPct}%` }}
          />
        </div>
        <div className="text-center mt-1">
          <span className="text-xs text-slate-500">
            {data.total_votes} indicadores analisados
          </span>
        </div>
      </div>

      {/* Votos detalhados */}
      {data.votes_detail && data.votes_detail.length > 0 && (
        <div className="space-y-1">
          {data.votes_detail.map((vote, i) => {
            const voteStyle = getDirectionStyle(vote.direction);
            return (
              <div
                key={i}
                className="flex items-center justify-between text-xs py-1 border-b border-slate-700/50 last:border-0"
              >
                <span className="text-slate-300">{vote.name}</span>
                <span className={voteStyle.text}>
                  {voteStyle.icon} {vote.reason}
                </span>
              </div>
            );
          })}
        </div>
      )}

      {/* Score modifier */}
      <div className="mt-3 pt-3 border-t border-slate-700">
        <div className="flex items-center justify-between text-xs">
          <Tooltip content={TOOLTIPS.modifier} showIcon={false}>
            <span className="text-slate-400">Modificador de score</span>
          </Tooltip>
          <span className={getModifierColor(data.confluence_score)}>
            {formatModifier(data.confluence_score)}
          </span>
        </div>
      </div>
    </section>
  );
};
