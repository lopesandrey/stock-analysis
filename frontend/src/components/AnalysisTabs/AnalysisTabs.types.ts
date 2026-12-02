import type {
  StockIndicators,
  StockAnalysisSummary,
} from "@/types/stock.types";
import type {
  AnalysisTab,
  AIAnalysisData,
} from "@/app/analysis/[ticker]/page.types";
import type { FundamentalData } from "@/types/fundamental.types";

export type MainAnalysisTab = "technical" | "fundamental";

export interface AnalysisTabsProps {
  activeTab: AnalysisTab;
  activeMainTab: MainAnalysisTab;
  analysis: StockAnalysisSummary;
  indicators: StockIndicators;
  currentPrice: number;
  ticker: string;
  aiAnalysis: AIAnalysisData;
  aiLoading: boolean;
  showPrompt: boolean;
  copied: boolean;
  // Fundamental data
  fundamentalData: FundamentalData | null;
  fundamentalLoading: boolean;
  fundamentalError: string | null;
  // Handlers
  onTabChange: (tab: AnalysisTab) => void;
  onMainTabChange: (tab: MainAnalysisTab) => void;
  onAITabClick: () => void;
  onFundamentalTabClick: () => void;
  onToggleShowPrompt: () => void;
  onCopyPrompt: () => void;
}
