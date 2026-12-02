import { Star, ThumbsUp, ThumbsDown, Pause, AlertTriangle } from "lucide-react";
import {
  RECOMMENDATION_GRADIENT,
  RECOMMENDATION_ICON_STYLE,
  RECOMMENDATION_TEXT_COLOR,
  RECOMMENDATION_DISPLAY,
  RISK_BADGE_STYLES,
  DEFAULT_RISK_STYLE,
  ALIGNMENT_STYLES,
} from "@/app/analysis/[ticker]/page.constants";
import type { RecommendationCardProps } from "./RecommendationCard.types";
import type {
  Recommendation,
  RiskLevel,
} from "@/app/analysis/[ticker]/page.types";
import { computeVerdict } from "./computeVerdict";

const RECOMMENDATION_ICONS: Record<Recommendation, React.ReactNode> = {
  COMPRA: <ThumbsUp className="w-8 h-8" />,
  VENDA: <ThumbsDown className="w-8 h-8" />,
  AGUARDAR: <Pause className="w-8 h-8" />,
  EVITAR: <AlertTriangle className="w-8 h-8" />,
};

const getStarsDisplay = (stars: number) => {
  return Array.from({ length: 5 }, (_, i) => (
    <Star
      key={i}
      className={`w-4 h-4 ${
        i < stars ? "fill-yellow-400 text-yellow-400" : "text-gray-600"
      }`}
    />
  ));
};

export const RecommendationCard = (props: RecommendationCardProps) => {
  const { analysis, confluence, smartTradePlanContext, aiAnalysis } = props;

  const verdict = computeVerdict(analysis, confluence, smartTradePlanContext, aiAnalysis);

  const recommendation = verdict.recommendation as Recommendation;
  const riskLevel = analysis.overallRisk as RiskLevel;

  const gradientStyle = RECOMMENDATION_GRADIENT[recommendation];
  const iconStyle = RECOMMENDATION_ICON_STYLE[recommendation];
  const textColor = RECOMMENDATION_TEXT_COLOR[recommendation];
  const display = RECOMMENDATION_DISPLAY[recommendation];
  const riskStyle = RISK_BADGE_STYLES[riskLevel] ?? DEFAULT_RISK_STYLE;
  const icon = RECOMMENDATION_ICONS[recommendation] ?? (
    <Pause className="w-8 h-8" />
  );
  const alignStyle = ALIGNMENT_STYLES[verdict.alignment];

  return (
    <section className="mb-6" data-testid="recommendation-card">
      <div className={`rounded-xl p-6 ${gradientStyle}`}>
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-6">
            <div className={`p-4 rounded-full ${iconStyle}`}>{icon}</div>
            <div>
              <p className="text-gray-400 text-sm mb-1">Recomendação</p>
              <h2 className={`text-3xl font-bold ${textColor}`}>
                {display.icon} {verdict.title ?? display.text}
              </h2>
              <p className="text-gray-300 mt-2">{verdict.description}</p>
              <div className="flex items-center gap-2 mt-1.5">
                <span className={`inline-block w-2 h-2 rounded-full ${alignStyle.dot}`} />
                <span className={`text-sm ${alignStyle.text}`}>
                  {verdict.alignmentLabel}
                </span>
              </div>
              {verdict.aiDisagreement && verdict.aiDisagreementNote && (
                <p className="text-amber-400/80 text-sm mt-1.5">
                  ⚠ Visão da IA: {verdict.aiDisagreementNote}
                </p>
              )}
            </div>
          </div>
          <div className="text-right">
            <div className="flex items-center gap-2 justify-end mb-2">
              <span className="text-gray-400 text-sm">Nível de Risco:</span>
              <span
                className={`px-3 py-1 rounded-lg text-sm font-semibold border ${riskStyle}`}
              >
                {analysis.overallRisk}
              </span>
            </div>
            <div className="text-4xl font-bold text-white">
              {analysis.score}/100
            </div>
            <div className="flex gap-0.5 justify-end mt-1">
              {getStarsDisplay(analysis.stars)}
            </div>
          </div>
        </div>

        {analysis.riskFactors && analysis.riskFactors.length > 0 && (
          <div className="mt-4 pt-4 border-t border-white/10">
            <p className="text-sm text-gray-400 mb-2">⚠️ Fatores de Risco:</p>
            <div className="flex flex-wrap gap-2">
              {analysis.riskFactors.map((factor, index) => (
                <span
                  key={index}
                  className="px-3 py-1 bg-red-500/10 border border-red-500/30 rounded-lg text-red-300 text-sm"
                >
                  {factor}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>
    </section>
  );
};
