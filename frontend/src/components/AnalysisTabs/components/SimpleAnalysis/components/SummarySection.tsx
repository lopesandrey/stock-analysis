/**
 * SummarySection - Displays the analysis summary with score, recommendation, and risk
 */
import { BarChart3 } from "lucide-react";
import {
  RISK_BADGE_STYLES,
  DEFAULT_RISK_STYLE,
  RECOMMENDATION_TEXT_COLOR,
} from "@/app/analysis/[ticker]/page.constants";
import type {
  Recommendation,
  RiskLevel,
} from "@/app/analysis/[ticker]/page.types";
import { generateSummaryPhrase } from "../helpers/analysisHelpers";
import { Tooltip } from "@/components/ui/Tooltip";

type SummarySectionProps = {
  score: number;
  stars: number;
  recommendation: string;
  confidence: number;
  overallRisk: string;
};

export const SummarySection = (props: SummarySectionProps) => {
  const { score, stars, recommendation, confidence, overallRisk } = props;

  const riskStyle =
    RISK_BADGE_STYLES[overallRisk as RiskLevel] ?? DEFAULT_RISK_STYLE;
  const starsDisplay = "⭐".repeat(Math.min(5, Math.max(0, stars)));
  const summaryPhrase = generateSummaryPhrase(score);

  const getRiskColor = () => {
    if (riskStyle.includes("emerald")) return "text-emerald-400";
    if (riskStyle.includes("red")) return "text-red-400";
    return "text-yellow-400";
  };

  const getRiskEmoji = () => {
    if (overallRisk === "BAIXO") return "🟢";
    if (overallRisk === "ALTO") return "🔴";
    return "🟡";
  };

  return (
    <div className="bg-slate-800/50 rounded-lg p-4">
      <div className="flex items-center gap-3 mb-4">
        <BarChart3 className="w-5 h-5 text-blue-400" />
        <p className="text-blue-400 font-medium">Resumo da Análise</p>
      </div>

      {/* Cards principais */}
      <div className="grid grid-cols-3 gap-4 text-center mb-4">
        <div className="bg-slate-700/50 rounded-lg p-3">
          <p className="text-gray-400 text-xs mb-1">
            <Tooltip content="Direção técnica dos indicadores: >60 indica alta, <40 indica baixa">
              <span>Tendência</span>
            </Tooltip>
          </p>
          <p className="text-2xl font-bold text-white">{score}</p>
          <Tooltip
            content="Força do sinal: 5⭐ = muito forte, 1⭐ = fraco"
            showIcon={false}
          >
            <span className="text-yellow-400 text-sm">{starsDisplay}</span>
          </Tooltip>
        </div>
        <div className="bg-slate-700/50 rounded-lg p-3">
          <p className="text-gray-400 text-xs mb-1">
            <Tooltip content="Sugestão baseada na análise técnica combinada">
              <span>Recomendação</span>
            </Tooltip>
          </p>
          <p
            className={`text-lg font-bold ${
              RECOMMENDATION_TEXT_COLOR[recommendation as Recommendation] ??
              "text-yellow-400"
            }`}
          >
            {recommendation}
          </p>
          <Tooltip
            content="Alinhamento dos indicadores entre si (não é confiança de compra)"
            showIcon={false}
          >
            <span className="text-gray-500 text-xs">
              {confidence}% consenso
            </span>
          </Tooltip>
        </div>
        <div className="bg-slate-700/50 rounded-lg p-3">
          <p className="text-gray-400 text-xs mb-1">
            <Tooltip content="Baseado em volatilidade, liquidez e condições de mercado">
              <span>Risco</span>
            </Tooltip>
          </p>
          <p className={`text-lg font-bold ${getRiskColor()}`}>{overallRisk}</p>
          <p className="text-gray-500 text-xs">{getRiskEmoji()}</p>
        </div>
      </div>

      {/* Legenda explicativa */}
      <div className="bg-gradient-to-r from-blue-900/30 to-purple-900/30 rounded-lg p-3 border border-blue-500/20">
        <p className="text-gray-300 text-sm leading-relaxed">
          💡 {summaryPhrase}
        </p>
        <p className="text-gray-500 text-xs mt-2 border-t border-gray-700 pt-2">
          📊 <strong>Tendência</strong>: indica direção técnica | 🎯{" "}
          <strong>Consenso</strong>: quão alinhados estão os indicadores | ⚠️{" "}
          <strong>Risco</strong>: volatilidade e liquidez
        </p>
      </div>
    </div>
  );
};
