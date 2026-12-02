"use client";

import { Tooltip } from "@/components/ui/Tooltip";
import type { InstitutionalFlowPanelProps } from "./InstitutionalFlowPanel.types";

const dirStyle = (dir: string) => {
  if (dir === "BULLISH" || dir === "ACUMULACAO" || dir === "ACUMULACAO_INSTITUCIONAL")
    return "text-emerald-400";
  if (dir === "BEARISH" || dir === "DISTRIBUICAO" || dir === "DISTRIBUICAO_INSTITUCIONAL")
    return "text-red-400";
  return "text-slate-400";
};

const dirIcon = (dir: string) => {
  if (dir === "BULLISH" || dir === "ACUMULACAO" || dir === "ACUMULACAO_INSTITUCIONAL")
    return "▲";
  if (dir === "BEARISH" || dir === "DISTRIBUICAO" || dir === "DISTRIBUICAO_INSTITUCIONAL")
    return "▼";
  return "●";
};

export const InstitutionalFlowPanel = ({ data }: InstitutionalFlowPanelProps) => {
  return (
    <section className="bg-slate-800 rounded-xl border border-slate-700 p-4">
      <div className="flex items-center justify-between mb-3">
        <Tooltip content="Detecta movimentos de dinheiro institucional: volume anormal, acumulação/distribuição, blocos de compra/venda.">
          <h3 className="text-md font-semibold text-white">
            Fluxo Institucional
          </h3>
        </Tooltip>
        <span
          className={`px-2 py-1 rounded-lg text-xs font-medium border ${
            data.flow_direction === "BULLISH"
              ? "bg-emerald-500/10 border-emerald-500/30 text-emerald-400"
              : data.flow_direction === "BEARISH"
                ? "bg-red-500/10 border-red-500/30 text-red-400"
                : "bg-slate-500/10 border-slate-500/30 text-slate-400"
          }`}
        >
          {data.flow_strength}
        </span>
      </div>

      {/* Score */}
      <div className="flex items-center justify-between mb-3 text-xs">
        <span className="text-slate-400">Flow Score</span>
        <span className={`font-bold ${dirStyle(data.flow_direction)}`}>
          {dirIcon(data.flow_direction)} {data.flow_score > 0 ? "+" : ""}{data.flow_score}
        </span>
      </div>

      {/* Smart Money */}
      <div className="flex items-center justify-between text-xs py-1 border-b border-slate-700/50">
        <span className="text-slate-400">Smart Money</span>
        <span className={dirStyle(data.smart_money_score.interpretation)}>
          {data.smart_money_score.score > 0 ? "+" : ""}{data.smart_money_score.score}
        </span>
      </div>

      {/* A/D Line */}
      <div className="flex items-center justify-between text-xs py-1 border-b border-slate-700/50">
        <span className="text-slate-400">A/D Line</span>
        <span className={dirStyle(data.ad_analysis.trend)}>
          {data.ad_analysis.trend === "ACUMULACAO" ? "Acumulacao" :
           data.ad_analysis.trend === "DISTRIBUICAO" ? "Distribuicao" : "Indefinido"}
          {data.ad_analysis.has_divergence && (
            <span className={`ml-1 ${data.ad_analysis.divergence_type === "BULLISH" ? "text-emerald-400" : "text-red-400"}`}>
              (div. {data.ad_analysis.divergence_type === "BULLISH" ? "alta" : "baixa"})
            </span>
          )}
        </span>
      </div>

      {/* Volume Spikes */}
      <div className="flex items-center justify-between text-xs py-1 border-b border-slate-700/50">
        <span className="text-slate-400">Volume Spikes</span>
        <span className={data.volume_spikes.detected ? "text-yellow-400" : "text-slate-500"}>
          {data.volume_spikes.detected
            ? `${data.volume_spikes.count} detectados`
            : "Nenhum"}
        </span>
      </div>

      {/* Blocos Institucionais */}
      {data.institutional_blocks.detected && (
        <div className="mt-2 space-y-1">
          {data.institutional_blocks.blocks.map((block, i) => (
            <div key={i} className="flex items-center justify-between text-[10px] text-slate-400">
              <span>
                Bloco {block.direction === "BULLISH" ? "compra" : "venda"} ({block.days_ago}d)
              </span>
              <span className={dirStyle(block.direction)}>
                Vol {block.volume_ratio}x | R$ {block.price_level}
              </span>
            </div>
          ))}
        </div>
      )}

      {/* Summary */}
      <p className="text-[10px] text-slate-500 mt-2">{data.summary}</p>
    </section>
  );
};
