// Import common types from stock.types.ts
import type { Recommendation, RiskLevel, Trend } from "./stock.types";

// Re-export to maintain compatibility
export type { Recommendation, RiskLevel, Trend };

export type ConfidenceLevel = "ALTA" | "MÉDIA" | "BAIXA";

export type TrendStrength = "FORTE" | "MODERADA" | "FRACA";

export type AnalysisSummary = {
  recommendation: Recommendation;
  confidenceLevel: ConfidenceLevel;
  confidencePercentage: number;
  trend: Trend;
  trendStrength: TrendStrength;
  mainReason: string;
};

export type TradeTarget = {
  level: number;
  price: number;
  percentageGain: number;
  reason: string;
};

export type StopLoss = {
  price: number;
  percentageLoss: number;
  type: "FIXO" | "TRAILING";
  reason: string;
};

export type EntryPoint = {
  price: number;
  type: "LIMIT" | "MARKET" | "STOP";
  condition: string;
};

export type TradeSetup = {
  type: "SWING_TRADE" | "DAY_TRADE" | "POSITION";
  entry: EntryPoint;
  targets: TradeTarget[];
  stopLoss: StopLoss;
  riskRewardRatio: number;
  positionSizeSuggestion: string;
};

export type TechnicalAnalysisDetails = {
  trend: {
    primaryTrend: string;
    secondaryTrend: string;
    movingAveragesAlignment: string;
    priceVsAverages: string;
  };
  momentum: {
    rsiAnalysis: string;
    macdAnalysis: string;
    divergences: string;
    stochasticAnalysis: string;
  };
  volume: {
    volumeTrend: string;
    volumeConfirmation: string;
    accumulationDistribution: string;
  };
  supportResistance: {
    keySupports: string[];
    keyResistances: string[];
    pricePosition: string;
  };
  patterns: {
    candlestickPatterns: string[];
    chartPatterns: string[];
    patternImplications: string;
  };
};

export type Signals = {
  bullish: string[];
  bearish: string[];
  neutral: string[];
};

export type RiskAssessment = {
  volatilityLevel: RiskLevel;
  liquidityLevel: RiskLevel;
  overallRisk: RiskLevel;
  maxRecommendedExposure: string;
  riskFactors: string[];
};

export type Timing = {
  idealEntryWindow: string;
  suggestedHoldingPeriod: string;
  keyEventsToWatch: string[];
};

export type Scenario = {
  condition: string;
  target: number;
  probability: string;
};

export type AlternativeScenarios = {
  bullishScenario: Scenario;
  bearishScenario: Scenario;
};

export type StockAnalysis = {
  ticker: string;
  analysisDate: string;
  summary: AnalysisSummary;
  tradeSetup: TradeSetup;
  technicalAnalysis: TechnicalAnalysisDetails;
  signals: Signals;
  riskAssessment: RiskAssessment;
  timing: Timing;
  alternativeScenarios: AlternativeScenarios;
  disclaimer: string;
};

export type AnalysisResponse = {
  success: boolean;
  data: StockAnalysis | null;
  rawResponse?: string;
  thinking?: string;
  error?: string;
};

// Pagination types
export type PaginationInfo = {
  page: number;
  pageSize: number;
  totalItems: number;
  totalPages: number;
  hasMore: boolean;
  startIndex: number;
  endIndex: number;
};

export type AnalyzeSelectedParams = {
  symbols: string[];
  page?: number;
  pageSize?: number;
};
