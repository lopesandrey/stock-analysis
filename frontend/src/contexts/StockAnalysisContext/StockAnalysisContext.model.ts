"use client";

import { useContext, useMemo, useCallback } from "react";
import { useAnalyzeSelected } from "@/hooks/services";
import { StockAnalysisContext } from "./StockAnalysisContext";
import type { StockBasic, TimeframeInterval } from "@/types";

export const useStockAnalysis = () => {
  const context = useContext(StockAnalysisContext);

  if (!context) {
    throw new Error(
      "useStockAnalysis must be used within a StockAnalysisProvider",
    );
  }

  const { state, dispatch } = context;

  // Mutation for analysis
  const { mutate: analyzeSelected, isPending: isMutating } =
    useAnalyzeSelected();

  // ============================================
  // Stock Selection
  // ============================================

  const toggleStock = useCallback(
    (ticker: string) => {
      dispatch({ type: "TOGGLE_STOCK", payload: ticker });
    },
    [dispatch],
  );

  const selectAll = useCallback(
    (stocks: StockBasic[]) => {
      const allTickers = stocks.map((s) => s.ticker);
      const allSelected = allTickers.every((t) =>
        state.selectedTickers.includes(t),
      );

      if (allSelected) {
        dispatch({ type: "CLEAR_SELECTION" });
      } else {
        dispatch({ type: "SELECT_STOCKS", payload: allTickers });
      }
    },
    [dispatch, state.selectedTickers],
  );

  const clearSelection = useCallback(() => {
    dispatch({ type: "CLEAR_SELECTION" });
  }, [dispatch]);

  // ============================================
  // Filtros
  // ============================================

  const setSearchTerm = useCallback(
    (term: string) => {
      dispatch({ type: "SET_SEARCH_TERM", payload: term });
    },
    [dispatch],
  );

  const setSectorFilter = useCallback(
    (sector: string) => {
      dispatch({ type: "SET_SECTOR_FILTER", payload: sector });
    },
    [dispatch],
  );

  // ============================================
  // Analysis
  // ============================================

  const handleAnalyze = useCallback(() => {
    if (state.selectedTickers.length === 0) return;

    dispatch({
      type: "START_ANALYSIS",
      payload: { symbols: state.selectedTickers, page: 1 },
    });

    analyzeSelected(
      {
        symbols: state.selectedTickers,
        page: 1,
        pageSize: 10,
        interval: state.selectedInterval,
      },
      {
        onSuccess: (result) => {
          if (result.data) {
            dispatch({
              type: "SET_ANALYSIS_RESULT",
              payload: {
                stocks: result.data,
                pagination: result.pagination || null,
              },
            });
          }
        },
        onError: () => {
          dispatch({ type: "SET_LOADING", payload: false });
        },
      },
    );
  }, [
    dispatch,
    analyzeSelected,
    state.selectedTickers,
    state.selectedInterval,
  ]);

  const handleLoadMore = useCallback(() => {
    if (!state.paginationInfo?.hasMore || state.isAnalyzing) return;

    const nextPage = state.currentPage + 1;
    dispatch({
      type: "START_ANALYSIS",
      payload: { symbols: state.symbolsToAnalyze, page: nextPage },
    });

    analyzeSelected(
      {
        symbols: state.symbolsToAnalyze,
        page: nextPage,
        pageSize: 10,
        interval: state.selectedInterval,
      },
      {
        onSuccess: (result) => {
          if (result.data) {
            dispatch({
              type: "APPEND_ANALYSIS_RESULT",
              payload: {
                stocks: result.data,
                pagination: result.pagination || null,
              },
            });
          }
        },
        onError: () => {
          dispatch({ type: "SET_LOADING", payload: false });
        },
      },
    );
  }, [
    dispatch,
    analyzeSelected,
    state.paginationInfo,
    state.currentPage,
    state.isAnalyzing,
    state.symbolsToAnalyze,
    state.selectedInterval,
  ]);

  const handleRefreshAnalysis = useCallback(() => {
    if (state.symbolsToAnalyze.length === 0) return;

    dispatch({
      type: "START_ANALYSIS",
      payload: { symbols: state.symbolsToAnalyze, page: 1 },
    });

    analyzeSelected(
      {
        symbols: state.symbolsToAnalyze,
        page: 1,
        pageSize: 10,
        interval: state.selectedInterval,
      },
      {
        onSuccess: (result) => {
          if (result.data) {
            dispatch({
              type: "SET_ANALYSIS_RESULT",
              payload: {
                stocks: result.data,
                pagination: result.pagination || null,
              },
            });
          }
        },
        onError: () => {
          dispatch({ type: "SET_LOADING", payload: false });
        },
      },
    );
  }, [
    dispatch,
    analyzeSelected,
    state.symbolsToAnalyze,
    state.selectedInterval,
  ]);

  const handleClearAnalysis = useCallback(() => {
    dispatch({ type: "CLEAR_ANALYSIS" });
  }, [dispatch]);

  const handleClearAll = useCallback(() => {
    dispatch({ type: "CLEAR_SELECTION" });
    dispatch({ type: "CLEAR_ANALYSIS" });
  }, [dispatch]);

  // ============================================
  // Settings
  // ============================================

  const handleIntervalChange = useCallback(
    (interval: TimeframeInterval) => {
      dispatch({ type: "SET_INTERVAL", payload: interval });
    },
    [dispatch],
  );

  // ============================================
  // Computed Values
  // ============================================

  const selectedTickersSet = useMemo(
    () => new Set(state.selectedTickers),
    [state.selectedTickers],
  );

  const hasAnalysisResults = state.analyzedStocks.length > 0;

  const isAnalyzing = state.isAnalyzing || isMutating;

  return {
    // Estado
    selectedTickers: state.selectedTickers,
    selectedTickersSet,
    searchTerm: state.searchTerm,
    sectorFilter: state.sectorFilter,
    analyzedStocks: state.analyzedStocks,
    paginationInfo: state.paginationInfo,
    currentPage: state.currentPage,
    selectedInterval: state.selectedInterval,
    isAnalyzing,
    isHydrated: state.isHydrated,
    hasAnalysisResults,
    lastAnalyzedAt: state.lastAnalyzedAt,

    // Selection
    toggleStock,
    selectAll,
    clearSelection,

    // Filtros
    setSearchTerm,
    setSectorFilter,

    // Analysis
    handleAnalyze,
    handleLoadMore,
    handleRefreshAnalysis,
    handleClearAnalysis,
    handleClearAll,

    // Settings
    handleIntervalChange,
  };
};
