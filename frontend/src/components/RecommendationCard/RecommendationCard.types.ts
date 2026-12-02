import type { StockAnalysisSummary, ConfluenceData, SmartTradePlanContext } from "@/types/stock.types";
import type { AIAnalysisData } from "@/app/analysis/[ticker]/page.types";

export type SignalAlignment = "ALIGNED" | "MOSTLY_ALIGNED" | "DIVERGENT" | "CONFLICTING";

export type VerdictResult = {
  recommendation: string;
  title?: string;
  description: string;
  conviction?: "FORTE" | "MODERADO" | "FRACO";
  alignment: SignalAlignment;
  alignmentLabel: string;
  aiDisagreement: boolean;
  aiDisagreementNote?: string;
};

export interface RecommendationCardProps {
  analysis: StockAnalysisSummary;
  confluence?: ConfluenceData;
  smartTradePlanContext?: SmartTradePlanContext;
  aiAnalysis?: AIAnalysisData;
}
