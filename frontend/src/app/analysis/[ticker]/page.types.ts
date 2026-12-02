import type { TimeframeInterval } from "@/types";
import type { StockDetail } from "@/types/stock.types";
import type { AIAnalysisResponse } from "@/services/api/stockApi";
import type { FundamentalData } from "@/types/fundamental.types";

export type AnalysisTab = "simple" | "ai";
export type MainAnalysisTab = "technical" | "fundamental";

export type Recommendation = "COMPRA" | "VENDA" | "AGUARDAR" | "EVITAR";

export type RiskLevel = "CRÍTICO" | "BAIXO" | "MÉDIO" | "MEDIO" | "ALTO";

export type Trend = "ALTA" | "BAIXA" | "LATERAL";

export type AIAnalysisData = AIAnalysisResponse["data"];

export interface AnalysisPageState {
  activeTab: AnalysisTab;
  activeMainTab: MainAnalysisTab;
  showPrompt: boolean;
  copied: boolean;
}

export interface AnalysisPageActions {
  setActiveTab: (tab: AnalysisTab) => void;
  setActiveMainTab: (tab: MainAnalysisTab) => void;
  handleAITabClick: () => void;
  handleFundamentalTabClick: () => void;
  handleCopyPrompt: () => void;
  toggleShowPrompt: () => void;
  refetch: () => void;
}

export interface AnalysisPageData {
  stock: StockDetail | null;
  aiAnalysis: AIAnalysisData;
  isLoading: boolean;
  isError: boolean;
  error: Error | null;
  isFetching: boolean;
  aiLoading: boolean;
  fundamentalData: FundamentalData | null;
  fundamentalLoading: boolean;
  fundamentalError: string | null;
}

export interface UseAnalysisPageReturn
  extends AnalysisPageState, AnalysisPageActions, AnalysisPageData {
  interval: TimeframeInterval;
  ticker: string;
}
