import Link from "next/link";
import { ArrowLeft, Clock, RefreshCw, Star } from "lucide-react";
import { useFavorites } from "@/hooks/useFavorites";
import { getTimeframeLabel } from "@/types";
import {
  formatCurrency,
  formatPercent,
  formatNumber,
} from "@/utils/formatters";
import { RECOMMENDATION_STYLES } from "@/app/analysis/[ticker]/page.constants";
import { UserMenu } from "@/components/auth";
import type { AnalysisHeaderProps } from "./AnalysisHeader.types";
import type { Recommendation } from "@/app/analysis/[ticker]/page.types";

export const AnalysisHeader = (props: AnalysisHeaderProps) => {
  const { stock, interval, isFetching, onRefresh } = props;
  const { isFavorite, toggle } = useFavorites();
  const favorited = isFavorite(stock.ticker);

  const recommendationStyle =
    RECOMMENDATION_STYLES[stock.analysis.recommendation as Recommendation] ??
    "bg-gray-600 text-white";

  return (
    <header
      className="bg-slate-800 border-b border-slate-700"
      data-testid="analysis-header"
    >
      <div className="max-w-7xl mx-auto px-4 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Link
              href="/"
              className="p-2 bg-slate-700 text-gray-300 rounded-lg hover:bg-slate-600 transition-colors"
              data-testid="back-button"
            >
              <ArrowLeft className="w-5 h-5" />
            </Link>
            <div>
              <div className="flex items-center gap-3">
                <h1 className="text-2xl font-bold text-white">
                  {stock.ticker}
                </h1>
                <span
                  className={`px-3 py-1 rounded-lg text-sm font-semibold ${recommendationStyle}`}
                >
                  {stock.analysis.recommendation}
                </span>
                <span className="inline-flex items-center gap-1 px-2 py-1 bg-blue-600/20 text-blue-400 text-xs font-medium rounded">
                  <Clock className="w-3 h-3" />
                  {getTimeframeLabel(interval)}
                </span>
                <button
                  type="button"
                  onClick={() => toggle(stock.ticker)}
                  className={`p-1.5 rounded-lg transition-colors ${
                    favorited
                      ? "text-amber-400"
                      : "text-slate-500 hover:text-amber-400"
                  }`}
                  aria-label={favorited ? `Remover ${stock.ticker} dos favoritos` : `Adicionar ${stock.ticker} aos favoritos`}
                >
                  <Star className="w-5 h-5" fill={favorited ? "currentColor" : "none"} />
                </button>
              </div>
              <p className="text-gray-400 text-sm">{stock.name}</p>
            </div>
          </div>
          <div className="flex items-center gap-4">
            <div className="text-right">
              <div className="flex items-center gap-2 justify-end">
                <span className="text-3xl font-bold text-white">
                  {formatCurrency(stock.price)}
                </span>
                <span
                  className={`text-sm font-semibold ${
                    stock.changePercent >= 0
                      ? "text-emerald-400"
                      : "text-red-400"
                  }`}
                >
                  {formatPercent(stock.changePercent)}
                </span>
              </div>
              <p className="text-gray-500 text-xs">
                Vol: {formatNumber(stock.volume)}
              </p>
            </div>
            <button
              onClick={onRefresh}
              disabled={isFetching}
              className="p-2 bg-slate-700 text-gray-300 rounded-lg hover:bg-slate-600 transition-colors disabled:opacity-50"
              data-testid="refresh-button"
            >
              <RefreshCw
                className={`w-5 h-5 ${isFetching ? "animate-spin" : ""}`}
              />
            </button>

            {/* User menu with logout */}
            <UserMenu />
          </div>
        </div>
      </div>
    </header>
  );
};
