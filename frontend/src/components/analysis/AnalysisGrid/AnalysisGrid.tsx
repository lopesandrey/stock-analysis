import { RefreshCw, ChevronRight, Clock, X } from "lucide-react";
import { AnalysisResultCard } from "@/components";
import { getTimeframeLabel } from "@/types";
import type { AnalysisGridProps } from "./AnalysisGrid.types";

export const AnalysisGrid = (props: AnalysisGridProps) => {
  const {
    analyzedStocks,
    paginationInfo,
    currentPage,
    isAnalyzing,
    selectedInterval,
    onLoadMore,
    onClear,
  } = props;

  const intervalLabel = getTimeframeLabel(selectedInterval);

  return (
    <div data-testid="analysis-grid">
      <div className="flex items-center justify-between mb-6 gap-3 flex-wrap">
        <div className="flex items-center gap-2 sm:gap-3 flex-wrap">
          <h2 className="text-xl font-bold text-white">
            📊 Resultado da Análise
          </h2>
          <span className="text-sm text-gray-400">
            ({analyzedStocks.length}
            {paginationInfo ? ` de ${paginationInfo.totalItems}` : ""})
          </span>
          <span className="inline-flex items-center gap-1 px-2 py-1 bg-blue-600/20 text-blue-400 text-xs font-medium rounded">
            <Clock className="w-3 h-3" />
            {intervalLabel}
          </span>
        </div>
        <button
          onClick={onClear}
          className="px-4 py-2 bg-slate-700 text-gray-300 rounded-lg hover:bg-slate-600 transition-colors flex items-center gap-2"
          data-testid="clear-analysis-button"
        >
          <X className="w-4 h-4" />
          Limpar
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 2xl:grid-cols-3 gap-4">
        {analyzedStocks.map((stock, index) => (
          <AnalysisResultCard
            key={stock.ticker}
            stock={stock}
            rank={index + 1}
            interval={selectedInterval}
          />
        ))}
      </div>

      {paginationInfo?.hasMore && (
        <div className="mt-6 flex flex-col items-center gap-2">
          <button
            onClick={onLoadMore}
            disabled={isAnalyzing}
            className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
            data-testid="load-more-button"
          >
            {isAnalyzing ? (
              <>
                <RefreshCw className="w-4 h-4 animate-spin" />
                Carregando página {currentPage}...
              </>
            ) : (
              <>
                <ChevronRight className="w-4 h-4" />
                Carregar mais (
                {paginationInfo.totalItems - analyzedStocks.length} restantes)
              </>
            )}
          </button>
          <p className="text-gray-500 text-sm">
            Página {paginationInfo.page} de {paginationInfo.totalPages}
          </p>
        </div>
      )}
    </div>
  );
};
