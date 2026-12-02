"use client";

import { useState, useMemo, useEffect } from "react";
import { useGetStocksBasic } from "@/hooks/services";
import { useStockAnalysis } from "@/contexts";
import {
  AppHeader,
  StockSidebar,
  MainContent,
  SidebarSearch,
  SidebarSectorFilter,
  SidebarStockList,
  SidebarActions,
  AnalysisEmptyState,
  AnalysisGrid,
  LoadingState,
  ErrorState,
  OpportunityScannerPanel,
  FavoritesBar,
} from "@/components";
import { AuthGuard } from "@/components/auth";
import { TIMEFRAME_OPTIONS } from "@/types";

export default function HomePage() {
  const [searchInput, setSearchInput] = useState("");
  const [searchQuery, setSearchQuery] = useState("");
  const [sidebarPage, setSidebarPage] = useState(1);

  // Basic stock data (pagination)
  const {
    stocks,
    totalStocks,
    totalPages,
    timestamp,
    isLoading: isLoadingBasic,
    isError: isErrorBasic,
    error: errorBasic,
    refetch: refetchBasic,
    isFetching: isFetchingBasic,
  } = useGetStocksBasic({
    search: searchQuery || undefined,
    page: sidebarPage,
  });

  // Analysis context (persisted)
  const {
    selectedTickers,
    selectedTickersSet,
    searchTerm,
    sectorFilter,
    analyzedStocks,
    paginationInfo,
    currentPage,
    selectedInterval,
    isAnalyzing,
    isHydrated,
    hasAnalysisResults,
    toggleStock,
    selectAll,
    setSearchTerm,
    setSectorFilter,
    handleAnalyze,
    handleLoadMore,
    handleRefreshAnalysis,
    handleClearAll,
    handleIntervalChange,
  } = useStockAnalysis();

  // Reset page when search or sector changes
  useEffect(() => {
    setSidebarPage(1);
  }, [searchQuery, sectorFilter]);

  // Filters stocks locally (local text filter + sector)
  const filteredStocks = useMemo(() => {
    return stocks.filter((stock) => {
      const matchesSearch =
        searchTerm === "" ||
        stock.ticker.toLowerCase().includes(searchTerm.toLowerCase()) ||
        stock.name.toLowerCase().includes(searchTerm.toLowerCase());

      const matchesSector =
        sectorFilter === "Todos" || stock.sector === sectorFilter;

      return matchesSearch && matchesSector;
    });
  }, [stocks, searchTerm, sectorFilter]);

  // List of unique sectors
  const sectors = useMemo(() => {
    const sectorSet = new Set(stocks.map((s) => s.sector));
    return ["Todos", ...Array.from(sectorSet).sort()];
  }, [stocks]);

  // Checks whether all items on the current page are selected
  const isAllSelected =
    filteredStocks.length > 0 &&
    filteredStocks.every((s) => selectedTickersSet.has(s.ticker));

  // Handlers
  const handleApiSearchSubmit = () => {
    setSearchQuery(searchInput.trim());
  };

  const handleApiSearchClear = () => {
    setSearchInput("");
    setSearchQuery("");
  };

  const handleSelectAll = () => {
    selectAll(filteredStocks);
  };

  const handleRefresh = () => {
    refetchBasic();
    if (hasAnalysisResults) {
      handleRefreshAnalysis();
    }
  };

  const handlePageChange = (page: number) => {
    setSidebarPage(page);
  };

  // Initial loading or waiting for hydration
  if (isLoadingBasic || !isHydrated) {
    return (
      <AuthGuard>
        <LoadingState
          title={
            isLoadingBasic ? "Carregando ações..." : "Restaurando sessão..."
          }
          message={
            isLoadingBasic
              ? "Buscando dados básicos"
              : "Recuperando seleção anterior"
          }
        />
      </AuthGuard>
    );
  }

  if (isErrorBasic) {
    return (
      <AuthGuard>
        <ErrorState
          title="Erro ao carregar dados"
          message={errorBasic?.message}
          onRetry={() => refetchBasic()}
        />
      </AuthGuard>
    );
  }

  return (
    <AuthGuard>
      <main className="h-screen overflow-hidden bg-slate-900" data-testid="home-page">
        <AppHeader
          stocksCount={totalStocks}
          timestamp={timestamp}
          selectedInterval={selectedInterval}
          timeframeOptions={TIMEFRAME_OPTIONS}
          onRefresh={handleRefresh}
          onIntervalChange={handleIntervalChange}
          isRefreshing={isFetchingBasic || isAnalyzing}
        />

        <div className="flex h-[calc(100vh-64px)]">
          <StockSidebar>
            <SidebarSearch
              searchInput={searchInput}
              searchQuery={searchQuery}
              isFetching={isFetchingBasic}
              onSearchInputChange={setSearchInput}
              onSubmit={handleApiSearchSubmit}
              onClear={handleApiSearchClear}
            />

            <SidebarSectorFilter
              sectorFilter={sectorFilter}
              sectors={sectors}
              onSectorFilterChange={setSectorFilter}
            />

            <SidebarStockList
              stocks={filteredStocks}
              selectedTickers={selectedTickersSet}
              onToggleStock={toggleStock}
              currentPage={sidebarPage}
              totalPages={totalPages}
              onPageChange={handlePageChange}
            />

            <SidebarActions
              selectedCount={selectedTickers.length}
              totalCount={filteredStocks.length}
              isAllSelected={isAllSelected}
              isAnalyzing={isAnalyzing}
              onSelectAll={handleSelectAll}
              onAnalyze={handleAnalyze}
            />
          </StockSidebar>

          <MainContent>
            <FavoritesBar />
            {hasAnalysisResults ? (
              <AnalysisGrid
                analyzedStocks={analyzedStocks}
                paginationInfo={paginationInfo}
                currentPage={currentPage}
                isAnalyzing={isAnalyzing}
                selectedInterval={selectedInterval}
                onLoadMore={handleLoadMore}
                onClear={handleClearAll}
              />
            ) : isAnalyzing ? (
              <LoadingState
                title="Analisando ações..."
                message={`Processando ${selectedTickers.length} ações selecionadas`}
              />
            ) : (
              <AnalysisEmptyState
                selectedCount={selectedTickers.length}
                onAnalyze={handleAnalyze}
              />
            )}
          </MainContent>

          <OpportunityScannerPanel />
        </div>
      </main>
    </AuthGuard>
  );
}
