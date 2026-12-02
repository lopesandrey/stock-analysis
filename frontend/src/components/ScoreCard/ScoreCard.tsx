import { Star, TrendingUp, TrendingDown, Minus } from "lucide-react";
import { TREND_COLORS } from "@/app/analysis/[ticker]/page.constants";
import type { ScoreCardProps } from "./ScoreCard.types";
import type { Trend } from "@/app/analysis/[ticker]/page.types";
import { Tooltip } from "@/components/ui/Tooltip";

const TREND_ICONS: Record<Trend, React.ReactNode> = {
  ALTA: <TrendingUp className="w-5 h-5 text-emerald-400" />,
  BAIXA: <TrendingDown className="w-5 h-5 text-red-400" />,
  LATERAL: <Minus className="w-5 h-5 text-yellow-400" />,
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

export const ScoreCard = (props: ScoreCardProps) => {
  const { analysis } = props;

  const trend = analysis.trend as Trend;
  const trendIcon = TREND_ICONS[trend] ?? (
    <Minus className="w-5 h-5 text-gray-400" />
  );

  return (
    <section
      className="bg-gradient-to-br from-blue-600 to-blue-800 rounded-xl p-6"
      data-testid="score-card"
    >
      <div className="flex items-center justify-between mb-4">
        <Tooltip content="Direção técnica dos indicadores: >60 indica alta, <40 indica baixa">
          <h2 className="text-lg font-semibold text-white">
            Tendência Técnica
          </h2>
        </Tooltip>
        <Tooltip
          content="Força do sinal: 5⭐ = muito forte, 1⭐ = fraco"
          showIcon={false}
        >
          <div className="flex gap-0.5">{getStarsDisplay(analysis.stars)}</div>
        </Tooltip>
      </div>

      <div className="text-center py-4">
        <div className="text-6xl font-bold text-white mb-2">
          {analysis.score}
        </div>
        <p className="text-blue-200 text-sm">de 100 pontos</p>
      </div>

      <div className="mt-4 pt-4 border-t border-blue-500/30">
        <div className="flex items-center justify-between text-sm">
          <Tooltip content="Mede quão alinhados estão os indicadores entre si (não é confiança de compra)">
            <span className="text-blue-200">Consenso</span>
          </Tooltip>
          <span className="text-white font-semibold">
            {analysis.confidence}%
          </span>
        </div>
        <div className="mt-2 h-2 bg-blue-900 rounded-full overflow-hidden">
          <div
            className="h-full bg-white rounded-full transition-all"
            style={{ width: `${analysis.confidence}%` }}
          />
        </div>
      </div>

      <div className="mt-4 flex items-center justify-center gap-2">
        {trendIcon}
        <span className="text-white font-medium">
          Tendência {analysis.trend} - {analysis.trendStrength}
        </span>
      </div>
    </section>
  );
};
