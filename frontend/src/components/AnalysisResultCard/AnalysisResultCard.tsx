import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  Target,
  Shield,
  ChevronRight,
  AlertTriangle,
  Star,
} from "lucide-react";
import { useFavorites } from "@/hooks/useFavorites";
import type { StockAnalyzed, TimeframeInterval } from "@/types";
import { formatCurrency, formatPercent } from "@/utils";
import {
  getStarsDisplay,
  getTrendIcon,
  getRecommendationBadgeClasses,
  getRiskBadgeClasses,
} from "@/utils/badges";

export type AnalysisResultCardProps = {
  stock: StockAnalyzed;
  rank: number;
  interval?: TimeframeInterval;
};

export const AnalysisResultCard = (props: AnalysisResultCardProps) => {
  const { stock, rank, interval } = props;

  const router = useRouter();
  const { isFavorite, toggle } = useFavorites();
  const favorited = isFavorite(stock.ticker);

  // Build URL with interval query param if provided
  const detailsUrl = interval
    ? `/analysis/${stock.ticker}?interval=${interval}`
    : `/analysis/${stock.ticker}`;

  const handleCardClick = (e: React.MouseEvent) => {
    // Prevent navigation if clicking on a button or internal link
    const target = e.target as HTMLElement;
    if (target.closest("button") || target.closest("a")) {
      return;
    }
    router.push(detailsUrl);
  };

  const returnColorClass = (value: number) =>
    value > 0 ? "text-emerald-400" : value < 0 ? "text-red-400" : "text-gray-400";

  const isBuy = stock.recommendation === "COMPRA";

  const cardClasses = isBuy
    ? "bg-gradient-to-br from-slate-800 to-slate-900 rounded-xl p-4 sm:p-5 border border-emerald-500/40 cursor-pointer hover:border-emerald-400/60 shadow-lg shadow-emerald-500/15 hover:shadow-xl hover:shadow-emerald-500/25 transition-all min-w-0"
    : "bg-gradient-to-br from-slate-800 to-slate-900 rounded-xl p-4 sm:p-5 border border-slate-700 cursor-pointer hover:border-blue-500/50 hover:shadow-lg hover:shadow-blue-500/10 transition-all min-w-0";

  const trendLabel =
    stock.trend === "ALTA"
      ? "ALTA"
      : stock.trend === "BAIXA"
        ? "BAIXA"
        : "NEUTRA";

  const trendColorClass =
    stock.trend === "ALTA"
      ? "text-emerald-400"
      : stock.trend === "BAIXA"
        ? "text-red-400"
        : "text-yellow-400";

  return (
    <div
      className={cardClasses}
      data-testid={`analysis-result-${stock.ticker}`}
      onClick={handleCardClick}
      role="button"
      tabIndex={0}
      onKeyDown={(e) => {
        if (e.key === "Enter" || e.key === " ") {
          router.push(detailsUrl);
        }
      }}
    >
      {/* Header: Rank + Ticker + Recommendation + Stars + Score */}
      <div className="flex items-start justify-between gap-2 mb-1 min-w-0">
        <div className="flex items-center gap-2 min-w-0">
          <div className="w-9 h-9 sm:w-10 sm:h-10 bg-blue-600 rounded-lg flex items-center justify-center text-white font-bold text-base sm:text-lg flex-shrink-0">
            {rank}
          </div>
          <div className="min-w-0">
            <div className="flex items-center gap-2 flex-wrap">
              <h3 className="font-bold text-white text-base sm:text-lg">{stock.ticker}</h3>
              <span
                className={`px-2 py-0.5 text-xs font-medium rounded border whitespace-nowrap ${getRecommendationBadgeClasses(
                  stock.recommendation,
                )}`}
              >
                {stock.recommendation}
              </span>
            </div>
          </div>
        </div>
        <div className="flex items-start gap-2 flex-shrink-0">
          <button
            type="button"
            onClick={(e) => {
              e.stopPropagation();
              toggle(stock.ticker);
            }}
            className={`p-1 rounded transition-colors ${
              favorited
                ? "text-amber-400"
                : "text-slate-500 hover:text-amber-400"
            }`}
            aria-label={favorited ? `Remover ${stock.ticker} dos favoritos` : `Adicionar ${stock.ticker} aos favoritos`}
          >
            <Star className="w-5 h-5" fill={favorited ? "currentColor" : "none"} />
          </button>
          <div className="flex flex-col items-end gap-1">
            <div className="flex gap-0.5">{getStarsDisplay(stock.stars)}</div>
            <span className="text-xs font-semibold text-blue-400">
              Score: {stock.score}
            </span>
          </div>
        </div>
      </div>

      {/* Sub-header: Name + Price + Returns */}
      <div className="ml-11 sm:ml-[52px] mb-4 min-w-0">
        <p className="text-xs text-gray-400 truncate">{stock.name}</p>
        <div className="flex items-baseline gap-2 sm:gap-3 mt-1 flex-wrap">
          <span className="text-base sm:text-lg font-bold text-white">
            {formatCurrency(stock.price)}
          </span>
          <span className={`text-xs font-medium ${returnColorClass(stock.return5d)}`}>
            5d: {stock.return5d > 0 ? "+" : ""}
            {stock.return5d.toFixed(1)}%
          </span>
          <span className={`text-xs font-medium ${returnColorClass(stock.return20d)}`}>
            20d: {stock.return20d > 0 ? "+" : ""}
            {stock.return20d.toFixed(1)}%
          </span>
        </div>
      </div>

      {/* Key metrics: Trend + Risk + R/R */}
      <div className="grid grid-cols-3 gap-1.5 sm:gap-2 mb-3">
        <div className="bg-slate-700/50 rounded-lg p-1.5 sm:p-2 text-center min-w-0">
          <div className="text-gray-400 text-[10px] sm:text-xs mb-1">Tendência</div>
          <div className="flex items-center justify-center gap-1">
            {getTrendIcon(stock.trend)}
            <span className={`font-semibold text-xs sm:text-sm ${trendColorClass}`}>
              {trendLabel}
            </span>
          </div>
        </div>
        <div className="bg-slate-700/50 rounded-lg p-1.5 sm:p-2 text-center min-w-0">
          <div className="text-gray-400 text-[10px] sm:text-xs mb-1">Risco</div>
          <span
            className={`inline-block px-1 sm:px-1.5 py-0.5 text-[10px] sm:text-xs font-medium rounded border ${getRiskBadgeClasses(
              stock.overallRisk,
            )}`}
          >
            {stock.overallRisk}
          </span>
        </div>
        <div className="bg-slate-700/50 rounded-lg p-1.5 sm:p-2 text-center min-w-0">
          <div className="text-gray-400 text-[10px] sm:text-xs mb-1">R/R</div>
          <span className="text-blue-400 font-semibold text-xs sm:text-sm">
            {stock.riskReward.toFixed(1)}x
          </span>
        </div>
      </div>

      {/* Targets: Alvo + Stop inline */}
      <div className="grid grid-cols-2 gap-2 sm:gap-3 mb-3">
        <div className="flex items-center gap-1 min-w-0">
          <Target className="w-3.5 h-3.5 text-emerald-400 flex-shrink-0" />
          <span className="text-emerald-400 font-semibold text-xs sm:text-sm truncate">
            {formatCurrency(stock.target1)}
          </span>
          <span className="text-[10px] sm:text-xs text-emerald-300 flex-shrink-0">
            {formatPercent(stock.target1Percent)}
          </span>
        </div>
        <div className="flex items-center gap-1 min-w-0">
          <Shield className="w-3.5 h-3.5 text-red-400 flex-shrink-0" />
          <span className="text-red-400 font-semibold text-xs sm:text-sm truncate">
            {formatCurrency(stock.stopLoss)}
          </span>
          <span className="text-[10px] sm:text-xs text-red-300 flex-shrink-0">
            {formatPercent(stock.stopPercent)}
          </span>
        </div>
      </div>

      {/* Signals: bullish + bearish */}
      {(stock.bullishSignals?.length > 0 || stock.bearishSignals?.length > 0) && (
        <div className="space-y-1 mb-3">
          {stock.bullishSignals?.slice(0, 2).map((signal, i) => (
            <p
              key={`bull-${i}`}
              className="text-xs text-emerald-300 bg-emerald-500/10 px-2 py-1 rounded break-words"
            >
              ✅ {signal}
            </p>
          ))}
          {stock.bearishSignals?.slice(0, 1).map((signal, i) => (
            <p
              key={`bear-${i}`}
              className="text-xs text-red-300 bg-red-500/10 px-2 py-1 rounded break-words"
            >
              ❌ {signal}
            </p>
          ))}
        </div>
      )}

      {/* Risk factors */}
      {stock.riskFactors.length > 0 && (
        <div className="mb-3">
          <div className="space-y-1">
            {stock.riskFactors.slice(0, 2).map((factor, i) => (
              <p
                key={i}
                className="text-xs text-yellow-300 bg-yellow-500/10 px-2 py-1 rounded flex items-start gap-1"
              >
                <AlertTriangle className="w-3 h-3 flex-shrink-0 mt-0.5" />
                <span className="break-words">{factor}</span>
              </p>
            ))}
          </div>
        </div>
      )}

      {/* Footer: just Details link */}
      <div className="flex items-center justify-end pt-3 border-t border-slate-700">
        <Link
          href={detailsUrl}
          className="flex items-center gap-1 text-blue-400 text-xs font-medium hover:text-blue-300 transition-colors"
        >
          Detalhes
          <ChevronRight className="w-4 h-4" />
        </Link>
      </div>
    </div>
  );
};
