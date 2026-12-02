import { useState, useEffect, useCallback } from "react";
import { useAnalyzeSelected } from "@/hooks/services";
import type { StockAnalyzed, PaginationData, TimeframeInterval } from "@/types";
import { DEFAULT_TIMEFRAME } from "@/types";

type UseHomeAnalysisReturn = {
  // State
  allAnalyzedStocks: StockAnalyzed[];
  paginationInfo: PaginationData | null;
  currentPage: number;
  isAnalyzing: boolean;
  selectedInterval: TimeframeInterval;

  // Handlers
  handleAnalyze: (selectedTickers: Set<string>) => void;
  handleLoadMore: () => void;
  handleClearAnalysis: () => void;
  handleIntervalChange: (interval: TimeframeInterval) => void;
};

export const useHomeAnalysis = (): UseHomeAnalysisReturn => {
  // State for analysis pagination
  const [currentPage, setCurrentPage] = useState(1);
  const [allAnalyzedStocks, setAllAnalyzedStocks] = useState<StockAnalyzed[]>(
    [],
  );
  const [paginationInfo, setPaginationInfo] = useState<PaginationData | null>(
    null,
  );
  const [symbolsToAnalyze, setSymbolsToAnalyze] = useState<string[]>([]);
  const [selectedInterval, setSelectedInterval] =
    useState<TimeframeInterval>(DEFAULT_TIMEFRAME);

  // Mutations
  const {
    mutate: analyzeSelected,
    data: analysisResult,
    isPending: isAnalyzing,
    reset: resetAnalysis,
  } = useAnalyzeSelected();

  // Updates state when new results are received
  useEffect(() => {
    if (analysisResult?.data) {
      if (currentPage === 1) {
        // First page: replace all
        setAllAnalyzedStocks(analysisResult.data);
      } else {
        // Subsequent pages: append to existing
        setAllAnalyzedStocks((prev) => [...prev, ...analysisResult.data]);
      }

      if (analysisResult.pagination) {
        setPaginationInfo(analysisResult.pagination);
      }
    }
  }, [analysisResult, currentPage]);

  // Handler for analyzing first page
  const handleAnalyze = useCallback(
    (selectedTickers: Set<string>) => {
      if (selectedTickers.size === 0) return;

      const symbols = Array.from(selectedTickers);
      setSymbolsToAnalyze(symbols);
      setCurrentPage(1);
      setAllAnalyzedStocks([]);
      setPaginationInfo(null);

      analyzeSelected({
        symbols,
        page: 1,
        pageSize: 10,
        interval: selectedInterval,
      });
    },
    [analyzeSelected, selectedInterval],
  );

  // Handler for loading more pages
  const handleLoadMore = useCallback(() => {
    if (!paginationInfo?.hasMore || isAnalyzing) return;

    const nextPage = currentPage + 1;
    setCurrentPage(nextPage);

    analyzeSelected({
      symbols: symbolsToAnalyze,
      page: nextPage,
      pageSize: 10,
      interval: selectedInterval,
    });
  }, [
    paginationInfo,
    currentPage,
    isAnalyzing,
    symbolsToAnalyze,
    analyzeSelected,
    selectedInterval,
  ]);

  // Handler for clearing analysis
  const handleClearAnalysis = useCallback(() => {
    resetAnalysis();
    setAllAnalyzedStocks([]);
    setPaginationInfo(null);
    setSymbolsToAnalyze([]);
    setCurrentPage(1);
  }, [resetAnalysis]);

  // Handler for changing timeframe interval
  const handleIntervalChange = useCallback((interval: TimeframeInterval) => {
    setSelectedInterval(interval);
  }, []);

  return {
    allAnalyzedStocks,
    paginationInfo,
    currentPage,
    isAnalyzing,
    selectedInterval,
    handleAnalyze,
    handleLoadMore,
    handleClearAnalysis,
    handleIntervalChange,
  };
};
