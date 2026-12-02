"use client";

import { Tooltip } from "@/components/ui/Tooltip";
import {
  getAlignmentStyle,
  getDirectionIcon,
  getScoreColor,
  formatAlignmentScore,
} from "./MultiTimeframePanel.helpers";
import type { MultiTimeframePanelProps } from "./MultiTimeframePanel.types";

export const MultiTimeframePanel = ({ data }: MultiTimeframePanelProps) => {
  const alignStyle = getAlignmentStyle(data.alignment_level);
  const dirIcon = getDirectionIcon(data.direction);

  return (
    <section className="bg-slate-800 rounded-xl border border-slate-700 p-4">
      <div className="flex items-center justify-between mb-3">
        <Tooltip content="Cruza sinais de 15m, 1h e 1d. Quando todos concordam, o sinal é mais confiável. Alinhamento forte adiciona até +8 ao score.">
          <h3 className="text-md font-semibold text-white">
            Multi-Timeframe
          </h3>
        </Tooltip>
        <span
          className={`px-2 py-1 rounded-lg text-xs font-medium border ${alignStyle.bg} ${alignStyle.color}`}
        >
          {alignStyle.label}
        </span>
      </div>

      {/* Alignment Score */}
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          <span className={`text-lg font-bold ${dirIcon.color}`}>
            {dirIcon.icon}
          </span>
          <span className="text-sm text-slate-300">{data.summary}</span>
        </div>
        <Tooltip content="Modificador aplicado ao score baseado no alinhamento multi-timeframe" showIcon={false}>
          <span
            className={`text-sm font-bold ${
              data.alignment_score > 0
                ? "text-emerald-400"
                : data.alignment_score < 0
                  ? "text-red-400"
                  : "text-slate-400"
            }`}
          >
            {formatAlignmentScore(data.alignment_score)}
          </span>
        </Tooltip>
      </div>

      {/* Timeframe Details */}
      <div className="space-y-2">
        {data.timeframe_details.map((tf) => {
          const tfDir = getDirectionIcon(tf.direction);
          const isSelected = tf.selected;
          return (
            <div
              key={tf.interval}
              className={`flex items-center justify-between text-xs py-1.5 border-b border-slate-700/50 last:border-0 rounded px-1 ${
                isSelected
                  ? "bg-blue-500/10 border-blue-500/30"
                  : ""
              }`}
            >
              <div className="flex items-center gap-2">
                <span className={`font-medium ${tfDir.color}`}>
                  {tfDir.icon}
                </span>
                <span className={`w-36 ${isSelected ? "text-blue-300 font-semibold" : "text-slate-300"}`}>
                  {tf.label}
                </span>
              </div>

              {tf.available ? (
                <div className="flex items-center gap-3">
                  <span className={getScoreColor(tf.score)}>
                    {tf.score}
                  </span>
                  <span
                    className={`px-1.5 py-0.5 rounded text-[10px] ${
                      tf.recommendation === "COMPRA"
                        ? "text-emerald-400 bg-emerald-500/10"
                        : tf.recommendation === "EVITAR" || tf.recommendation === "VENDA"
                          ? "text-red-400 bg-red-500/10"
                          : "text-yellow-400 bg-yellow-500/10"
                    }`}
                  >
                    {tf.recommendation}
                  </span>
                  {tf.rsi != null && (
                    <Tooltip content={`RSI: ${tf.rsi}`} showIcon={false}>
                      <span className="text-slate-500">
                        RSI {tf.rsi}
                      </span>
                    </Tooltip>
                  )}
                </div>
              ) : (
                <span className="text-slate-600 italic">Indisponivel</span>
              )}
            </div>
          );
        })}
      </div>
    </section>
  );
};
