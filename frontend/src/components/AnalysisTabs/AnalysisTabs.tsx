import * as Tabs from "@radix-ui/react-tabs";
import {
  Brain,
  Sparkles,
  BarChart3,
  PieChart,
  RefreshCw,
  AlertCircle,
} from "lucide-react";
import type { AnalysisTabsProps, MainAnalysisTab } from "./AnalysisTabs.types";
import {
  TabButton,
  SimpleAnalysisContent,
  AIAnalysisContent,
} from "./components";
import { FundamentalIndicators } from "@/components/FundamentalIndicators";

export const AnalysisTabs = (props: AnalysisTabsProps) => {
  const {
    activeTab,
    activeMainTab,
    analysis,
    indicators,
    currentPrice,
    ticker,
    aiAnalysis,
    aiLoading,
    showPrompt,
    copied,
    fundamentalData,
    fundamentalLoading,
    fundamentalError,
    onTabChange,
    onMainTabChange,
    onAITabClick,
    onFundamentalTabClick,
    onToggleShowPrompt,
    onCopyPrompt,
  } = props;

  const handleMainTabChange = (value: string) => {
    const tab = value as MainAnalysisTab;
    onMainTabChange(tab);

    // Auto-load fundamental data when switching to that tab
    if (tab === "fundamental" && !fundamentalData && !fundamentalLoading) {
      onFundamentalTabClick();
    }
  };

  return (
    <section
      className="bg-gradient-to-br from-purple-900/30 to-blue-900/30 rounded-xl border border-purple-500/30"
      data-testid="analysis-tabs"
    >
      <Tabs.Root
        value={activeMainTab}
        onValueChange={handleMainTabChange}
        className="w-full"
      >
        {/* Main Tabs Header */}
        <Tabs.List
          className="flex border-b border-purple-500/20"
          aria-label="Tipo de Análise"
        >
          <Tabs.Trigger
            value="technical"
            className="flex-1 px-6 py-4 text-sm font-medium text-gray-400 hover:text-white 
                       data-[state=active]:text-white data-[state=active]:border-b-2 
                       data-[state=active]:border-purple-500 transition-colors
                       flex items-center justify-center gap-2"
          >
            <BarChart3 className="w-4 h-4" />
            Análise Técnica
            <Sparkles className="w-3 h-3 text-yellow-400" />
          </Tabs.Trigger>
          <Tabs.Trigger
            value="fundamental"
            className="flex-1 px-6 py-4 text-sm font-medium text-gray-400 hover:text-white 
                       data-[state=active]:text-white data-[state=active]:border-b-2 
                       data-[state=active]:border-purple-500 transition-colors
                       flex items-center justify-center gap-2"
          >
            <PieChart className="w-4 h-4" />
            Análise Fundamentalista
          </Tabs.Trigger>
        </Tabs.List>

        {/* Technical Analysis Content */}
        <Tabs.Content value="technical" className="p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-md font-medium text-gray-300 flex items-center gap-2">
              <Brain className="w-4 h-4 text-purple-400" />
              Indicadores e Sinais Técnicos
            </h3>
          </div>

          {/* Sub-tabs for Simple/AI analysis */}
          <div className="flex gap-2 mb-4">
            <TabButton
              active={activeTab === "simple"}
              onClick={() => onTabChange("simple")}
              icon={<BarChart3 className="w-4 h-4" />}
              label="Análise Simples"
              testId="tab-simple"
            />
            <TabButton
              active={activeTab === "ai"}
              onClick={onAITabClick}
              icon={<Brain className="w-4 h-4" />}
              label="Análise com IA"
              testId="tab-ai"
            />
          </div>

          {activeTab === "simple" && (
            <SimpleAnalysisContent
              analysis={analysis}
              indicators={indicators}
              currentPrice={currentPrice}
              aiAnalysis={aiAnalysis}
              showPrompt={showPrompt}
              copied={copied}
              onToggleShowPrompt={onToggleShowPrompt}
              onCopyPrompt={onCopyPrompt}
            />
          )}

          {activeTab === "ai" && (
            <>
              {aiLoading && (
                <div className="text-center py-8" data-testid="ai-loading">
                  <Brain className="w-12 h-12 text-purple-400 animate-pulse mx-auto mb-3" />
                  <p className="text-gray-400">Gerando análise com IA...</p>
                </div>
              )}

              {!aiLoading && aiAnalysis && (
                <div className="space-y-4" data-testid="ai-analysis-content">
                  <AIAnalysisContent
                    calculatedAnalysis={aiAnalysis.calculatedAnalysis}
                    aiAnalysis={aiAnalysis.aiAnalysis}
                  />
                </div>
              )}
            </>
          )}
        </Tabs.Content>

        {/* Fundamental Analysis Content */}
        <Tabs.Content value="fundamental" className="p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-md font-medium text-gray-300 flex items-center gap-2">
              <PieChart className="w-4 h-4 text-purple-400" />
              Indicadores Fundamentalistas
            </h3>
            {fundamentalError && (
              <button
                onClick={onFundamentalTabClick}
                className="px-3 py-1.5 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors text-xs font-medium"
              >
                Tentar novamente
              </button>
            )}
          </div>

          {fundamentalLoading && (
            <div className="text-center py-12">
              <RefreshCw className="w-10 h-10 text-purple-400 animate-spin mx-auto mb-4" />
              <p className="text-gray-400">
                Carregando dados fundamentalistas...
              </p>
              <p className="text-gray-500 text-sm mt-1">
                Buscando P/L, ROE, Margens e outros indicadores
              </p>
            </div>
          )}

          {fundamentalError && !fundamentalLoading && (
            <div className="text-center py-12">
              <AlertCircle className="w-10 h-10 text-red-400 mx-auto mb-4" />
              <p className="text-red-400 font-medium">Erro ao carregar dados</p>
              <p className="text-gray-500 text-sm mt-1">{fundamentalError}</p>
            </div>
          )}

          {fundamentalData && !fundamentalLoading && (
            <FundamentalIndicators data={fundamentalData} ticker={ticker} />
          )}

          {!fundamentalData && !fundamentalLoading && !fundamentalError && (
            <div className="text-center py-12 text-gray-400">
              <PieChart className="w-14 h-14 mx-auto mb-4 opacity-40" />
              <p className="text-lg">Carregando análise fundamentalista...</p>
              <p className="text-sm mt-2 text-gray-500">
                P/L, P/VP, ROE, ROA, Margens, Endividamento e mais
              </p>
            </div>
          )}
        </Tabs.Content>
      </Tabs.Root>
    </section>
  );
};
