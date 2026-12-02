"use client";

import { Tooltip } from "@/components/ui/Tooltip";
import {
  getRegimeStyle,
  formatChange,
  getChangeColor,
  getModifierColor,
} from "./MacroPanel.helpers";
import type { MacroPanelProps } from "./MacroPanel.types";

export const MacroPanel = ({ data }: MacroPanelProps) => {
  const ibovRegime = getRegimeStyle(data.ibov.regime);
  const usdRegime = getRegimeStyle(data.usdBrl.regime);

  return (
    <section className="bg-slate-800 rounded-xl border border-slate-700 p-4">
      <Tooltip content="Contexto macroeconômico que afeta a análise: tendência do IBOV, câmbio USD/BRL e impacto no setor.">
        <h3 className="text-md font-semibold text-white mb-3">
          Contexto Macro
        </h3>
      </Tooltip>

      {/* IBOV */}
      <div className="space-y-2">
        <div className="flex items-center justify-between">
          <span className="text-xs text-slate-400">IBOV</span>
          <span className={`px-2 py-0.5 rounded text-[10px] font-medium border ${ibovRegime.bg} ${ibovRegime.color}`}>
            {ibovRegime.label}
          </span>
        </div>

        {data.ibov.price && (
          <div className="flex items-center justify-between text-xs">
            <span className="text-slate-500">
              {data.ibov.price.toLocaleString("pt-BR")} pts
            </span>
            <div className="flex gap-3">
              <Tooltip content="Variação em 1 dia" showIcon={false}>
                <span className={getChangeColor(data.ibov.change1d)}>
                  1d: {formatChange(data.ibov.change1d)}
                </span>
              </Tooltip>
              <Tooltip content="Variação em 5 dias" showIcon={false}>
                <span className={getChangeColor(data.ibov.change5d)}>
                  5d: {formatChange(data.ibov.change5d)}
                </span>
              </Tooltip>
            </div>
          </div>
        )}

        {data.ibov.rsi != null && (
          <div className="flex items-center justify-between text-xs">
            <span className="text-slate-500">RSI IBOV</span>
            <span
              className={
                data.ibov.rsi > 70
                  ? "text-red-400"
                  : data.ibov.rsi < 30
                    ? "text-emerald-400"
                    : "text-slate-300"
              }
            >
              {data.ibov.rsi}
            </span>
          </div>
        )}
      </div>

      {/* Divider */}
      <div className="border-t border-slate-700 my-3" />

      {/* USD/BRL */}
      <div className="space-y-2">
        <div className="flex items-center justify-between">
          <span className="text-xs text-slate-400">USD/BRL</span>
          <span className={`px-2 py-0.5 rounded text-[10px] font-medium border ${usdRegime.bg} ${usdRegime.color}`}>
            {usdRegime.label}
          </span>
        </div>

        {data.usdBrl.price && (
          <div className="flex items-center justify-between text-xs">
            <span className="text-slate-500">
              R$ {data.usdBrl.price.toFixed(2)}
            </span>
            <span className={getChangeColor(data.usdBrl.change5d)}>
              5d: {formatChange(data.usdBrl.change5d)}
            </span>
          </div>
        )}
      </div>

      {/* Divider */}
      <div className="border-t border-slate-700 my-3" />

      {/* Impacto setorial */}
      <div className="space-y-2">
        <div className="flex items-center justify-between text-xs">
          <Tooltip
            content="Bônus ou penalidade aplicado ao score baseado no impacto macro no setor. Varia de -10 a +10."
            showIcon={false}
          >
            <span className="text-slate-400">
              Impacto no setor ({data.sectorImpact.sector_category})
            </span>
          </Tooltip>
          <span className={getModifierColor(data.macroModifier)}>
            {data.macroModifier > 0 ? "+" : ""}
            {data.macroModifier}
          </span>
        </div>

        {data.sectorImpact.reasons.length > 0 && (
          <div className="space-y-0.5">
            {data.sectorImpact.reasons.map((reason, i) => (
              <p key={i} className="text-[10px] text-slate-500">
                {reason}
              </p>
            ))}
          </div>
        )}
      </div>
    </section>
  );
};
