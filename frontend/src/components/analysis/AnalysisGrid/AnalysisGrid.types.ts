import type { StockAnalyzed, TimeframeInterval, PaginationInfo } from "@/types";

export type AnalysisGridProps = {
  analyzedStocks: StockAnalyzed[];
  paginationInfo: PaginationInfo | null;
  currentPage: number;
  isAnalyzing: boolean;
  selectedInterval: TimeframeInterval;
  onLoadMore: () => void;
  onClear: () => void;
};
