"use client";

import Link from "next/link";
import { RefreshCw, AlertCircle, Clock, BarChart3 } from "lucide-react";
import { getTimeframeLabel } from "@/types";
import { useAnalysisPage } from "./page.model";
import {
  AnalysisHeader,
  RecommendationCard,
  AnalysisTabs,
  TechnicalSignals,
  ScoreCard,
  CategoryScoresChart,
  IndicatorsPanel,
  SimulatorPanel,
  CandlestickPatterns,
  StockChart,
  FibonacciLevels,
  AdvancedIndicators,
  fromStockDetail,
  ConfluencePanel,
  CompositeScorePanel,
  MacroPanel,
  MultiTimeframePanel,
  PatternsPanel,
  InstitutionalFlowPanel,
  TradePlanCard,
  BacktestingHistory,
} from "@/components";
import { useMultiTimeframe } from "@/hooks/services";

export default function AnalysisPage() {
  const {
    ticker,
    interval,
    activeTab,
    activeMainTab,
    showPrompt,
    copied,
    stock,
    aiAnalysis,
    isLoading,
    isError,
    error,
    isFetching,
    aiLoading,
    fundamentalData,
    fundamentalLoading,
    fundamentalError,
    setActiveTab,
    setActiveMainTab,
    handleAITabClick,
    handleFundamentalTabClick,
    handleCopyPrompt,
    toggleShowPrompt,
    refetch,
  } = useAnalysisPage();

  const { data: mtfResponse } = useMultiTimeframe(ticker, true, interval);
  const mtfData = mtfResponse?.data;

  if (isLoading) {
    return (
      <div className="min-h-screen bg-slate-900 flex items-center justify-center">
        <div className="text-center" data-testid="loading-container">
          <RefreshCw className="w-12 h-12 text-blue-500 animate-spin mx-auto mb-4" />
          <h2 className="text-xl text-white font-semibold">
            Analisando {ticker}...
          </h2>
          <p className="text-gray-400 mt-2">
            Calculando indicadores e gerando análise
          </p>
        </div>
      </div>
    );
  }

  if (isError || !stock) {
    return (
      <div className="min-h-screen bg-slate-900 flex items-center justify-center">
        <div className="text-center max-w-md" data-testid="error-container">
          <AlertCircle className="w-12 h-12 text-red-500 mx-auto mb-4" />
          <h2 className="text-xl text-white font-semibold">
            Erro ao carregar dados
          </h2>
          <p className="text-gray-400 mt-2 mb-4">
            {error?.message || "Ação não encontrada"}
          </p>
          <div className="flex gap-3 justify-center">
            <Link
              href="/"
              className="px-4 py-2 bg-slate-700 text-white rounded-lg hover:bg-slate-600 transition-colors"
            >
              Voltar ao Ranking
            </Link>
            <button
              onClick={refetch}
              className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
              data-testid="retry-button"
            >
              Tentar novamente
            </button>
          </div>
        </div>
      </div>
    );
  }

  const { analysis, indicators, history } = stock;

  return (
    <main className="min-h-screen bg-slate-900" data-testid="analysis-page">
      <AnalysisHeader
        stock={stock}
        interval={interval}
        isFetching={isFetching}
        onRefresh={refetch}
      />

      <div className="max-w-7xl mx-auto px-4 py-6">
        <RecommendationCard
          analysis={analysis}
          confluence={stock.confluence}
          smartTradePlanContext={stock.smartTradePlan?.context}
          aiAnalysis={aiAnalysis}
        />
        <TradePlanCard
          analysis={analysis}
          currentPrice={stock.price}
          smartTradePlan={stock.smartTradePlan}
          aiAnalysis={aiAnalysis}
        />

        <SimulatorPanel
          ticker={stock.ticker}
          currentPrice={stock.price}
          stockName={stock.name}
        />

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 space-y-6">
            {/* Main Analysis Tabs - Technical and Fundamental */}
            <AnalysisTabs
              activeTab={activeTab}
              activeMainTab={activeMainTab}
              analysis={analysis}
              indicators={indicators}
              currentPrice={stock.price}
              ticker={ticker}
              aiAnalysis={aiAnalysis}
              aiLoading={aiLoading}
              showPrompt={showPrompt}
              copied={copied}
              fundamentalData={fundamentalData}
              fundamentalLoading={fundamentalLoading}
              fundamentalError={fundamentalError}
              onTabChange={setActiveTab}
              onMainTabChange={setActiveMainTab}
              onAITabClick={handleAITabClick}
              onFundamentalTabClick={handleFundamentalTabClick}
              onToggleShowPrompt={toggleShowPrompt}
              onCopyPrompt={handleCopyPrompt}
            />

            <section className="bg-slate-800 rounded-xl border border-slate-700 p-4">
              <h2 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
                <BarChart3 className="w-5 h-5 text-blue-400" />
                Gráfico de Preços
                <span className="inline-flex items-center gap-1 px-2 py-1 bg-blue-600/20 text-blue-400 text-xs font-medium rounded ml-2">
                  <Clock className="w-3 h-3" />
                  {getTimeframeLabel(interval)}
                </span>
              </h2>
              <StockChart data={history} />
            </section>

            <TechnicalSignals
              bullish={analysis.signals.bullish}
              bearish={analysis.signals.bearish}
              neutral={analysis.signals.neutral}
            />

            <CandlestickPatterns patterns={stock.patterns || []} />

            <AdvancedIndicators
              data={fromStockDetail(indicators, stock.price, analysis)}
            />

            <BacktestingHistory ticker={ticker} />
          </div>

          <div className="space-y-6">
            <ScoreCard analysis={analysis} />
            {stock.compositeScore && (
              <CompositeScorePanel data={stock.compositeScore} />
            )}
            {analysis.categoryScores && (
              <CategoryScoresChart
                categoryScores={analysis.categoryScores}
                totalScore={analysis.score}
              />
            )}
            {stock.confluence && (
              <ConfluencePanel data={stock.confluence} />
            )}
            {stock.macroContext && (
              <MacroPanel data={stock.macroContext} />
            )}
            {mtfData && (
              <MultiTimeframePanel data={mtfData} />
            )}
            {stock.historicalPatterns && stock.historicalPatterns.patterns.length > 0 && (
              <PatternsPanel data={stock.historicalPatterns} />
            )}
            {stock.institutionalFlow && (
              <InstitutionalFlowPanel data={stock.institutionalFlow} />
            )}
            <IndicatorsPanel
              indicators={indicators}
              currentPrice={stock.price}
            />
            {indicators.fibonacci && (
              <FibonacciLevels
                fibonacci={indicators.fibonacci}
                currentPrice={stock.price}
              />
            )}
          </div>
        </div>
      </div>
    </main>
  );
}
