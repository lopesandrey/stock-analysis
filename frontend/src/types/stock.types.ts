// Stock types for the ranking and basic data
export type AnalysisPeriod = "1mo" | "3mo" | "6mo" | "1y" | "2y";

export type DataInterval = "1d" | "1wk" | "1mo";

// ==========================================
// TIMEFRAME TYPES (Dynamic Interval Selection)
// ==========================================

/**
 * Supported time intervals for analysis
 * - 15m: 15 minutes (day trade)
 * - 1h: 1 hour (scalping/day trade)
 * - 1d: Daily (swing trade - default)
 */
export type TimeframeInterval = "15m" | "1h" | "1d";

/**
 * Timeframe option for UI dropdown
 */
export type TimeframeOption = {
  value: TimeframeInterval;
  label: string;
  description: string;
};

/**
 * Available timeframe options
 */
export const TIMEFRAME_OPTIONS: TimeframeOption[] = [
  { value: "15m", label: "15 Min", description: "Day Trade" },
  { value: "1h", label: "1 Hora", description: "Scalping" },
  { value: "1d", label: "Diário", description: "Swing Trade" },
];

/**
 * Default timeframe interval
 */
export const DEFAULT_TIMEFRAME: TimeframeInterval = "1d";

/**
 * Get label for a timeframe interval
 */
export const getTimeframeLabel = (interval: TimeframeInterval): string => {
  const option = TIMEFRAME_OPTIONS.find((opt) => opt.value === interval);
  return option?.label ?? "Diário";
};

export type StockSector =
  | "financeiro"
  | "energia"
  | "commodities"
  | "varejo"
  | "utilities"
  | "tecnologia"
  | "saude";

export type StockQuote = {
  ticker: string;
  name: string;
  price: number;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
  change: number;
  changePercent: number;
  marketCap?: number;
  updatedAt: string;
};

export type PriceRecord = {
  date: string;
  timestamp?: number;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
};

export type StockHistory = {
  ticker: string;
  period: AnalysisPeriod;
  interval: DataInterval;
  totalRecords: number;
  history: PriceRecord[];
};

// Types for the stock ranking
export type StockRanking = {
  ticker: string;
  name: string;
  score: number;
  stars: number;
  price: number;
  target1: number;
  target1Percent: number;
  target2: number;
  target2Percent: number;
  stopLoss: number;
  stopPercent: number;
  timeEstimate: string;
  riskReward: number;
  trend: "ALTA" | "BAIXA" | "LATERAL";
  rsi: number;
  sma20: number;
  sma50: number;
  volume: number;
  atr: number;
};

export type RankingResponse = {
  success: boolean;
  data: StockRanking[];
  analyzedAt: string;
  totalStocks: number;
  error?: string;
};

// Types for an individual stock's details
export type StockDetail = {
  ticker: string;
  name: string;
  price: number;
  change: number;
  changePercent: number;
  volume: number;
  marketCap?: number;
  history: PriceRecord[];
  indicators: StockIndicators;
  analysis: StockAnalysisSummary;
  patterns?: CandlestickPattern[];
  compositeScore?: CompositeScore;
  confluence?: ConfluenceData;
  advancedAnalysis?: AdvancedAnalysisData;
  macroContext?: MacroContext;
  historicalPatterns?: {
    patterns: Array<{
      type: string;
      description: string;
      win_rate: number;
      avg_return: number;
      sample_size: number;
      strength: string;
      adjustment: number;
      trend?: string;
    }>;
    total_patterns: number;
    confidence_adjustment: number;
    has_strong_pattern: boolean;
  };
  institutionalFlow?: {
    flow_score: number;
    flow_direction: string;
    flow_strength: string;
    volume_spikes: { detected: boolean; count: number; spikes: Array<{ days_ago: number; volume_ratio: number; price_change: number; direction: string }>; latest_ratio: number };
    ad_analysis: { trend: string; has_divergence: boolean; divergence_type: string | null };
    smart_money_score: { score: number; interpretation: string };
    institutional_blocks: { detected: boolean; count: number; blocks: Array<{ days_ago: number; volume_ratio: number; direction: string; price_level: number }> };
    summary: string;
  };
  smartTradePlan?: SmartTradePlan;
};

// Smart Trade Plan (Market Context + Entry/Exit/Short strategies)
export type SmartTradePlanCondition = {
  trigger: string;
  label: string;
  met: boolean;
  level?: number | null;
};

export type SmartEntryZone = {
  type: "agressiva" | "conservadora" | "segura";
  price: number;
  condition: string;
};

export type SmartLongStrategy = {
  action: "COMPRAR" | "COMPRA_CONDICIONAL" | "AGUARDAR" | "NAO_OPERAR";
  reason: string;
  conditions: SmartTradePlanCondition[];
  entryZones: SmartEntryZone[];
  invalidation: string;
  conditionsMet: number;
  conditionsTotal: number;
};

export type SmartShortStrategy = {
  setupQuality: "FORTE" | "MODERADO" | "FRACO" | "INVIAVEL";
  reason: string;
  entryConditions: SmartTradePlanCondition[];
  entryZone: { min: number; max: number };
  stopLoss: number;
  target1: number;
  target2: number;
  riskReward: number;
  shortSqueezeRisk: "ALTO" | "MEDIO" | "BAIXO";
  warnings: string[];
};

export type SmartExitStrategy = {
  trailingStop: number;
  trailingStopPct: number;
  partialExit: { price: number; percent: number; condition: string };
  fullExit: { price: number; condition: string };
  sellSignals: string[];
  holdConditions: string[];
};

export type SmartTradePlanContext = {
  type: string;
  label: string;
  description: string;
  severity: "CRITICAL" | "WARNING" | "NEUTRAL" | "POSITIVE";
};

export type SmartTradePlan = {
  context: SmartTradePlanContext;
  longStrategy: SmartLongStrategy;
  shortStrategy: SmartShortStrategy;
  exitStrategy: SmartExitStrategy;
};

// Contexto macro (IBOV, USD/BRL, impacto setorial)
export type MacroContext = {
  ibov: {
    price: number | null;
    change1d: number | null;
    change5d: number | null;
    change20d: number | null;
    regime: string;
    rsi: number | null;
  };
  usdBrl: {
    price: number | null;
    change5d: number | null;
    regime: string;
  };
  sectorImpact: {
    sector_category: string;
    macro_impact_score: number;
    reasons: string[];
  };
  macroModifier: number;
};

// Composite score (technical + fundamental)
export type CompositeScore = {
  technicalScore: number;
  fundamentalScore: number | null;
  compositeScore: number;
  technicalWeight: number;
  fundamentalWeight: number;
  flagModifier: number;
  flagsApplied: string[];
  hasFundamental: boolean;
};

// Signal confluence (CSS)
export type ConfluenceVote = {
  name: string;
  direction: "BULLISH" | "BEARISH" | "NEUTRAL";
  weight: number;
  reason: string;
};

export type ConfluenceData = {
  confluence_score: number;
  confluence_ratio: number;
  direction: "BULLISH" | "BEARISH" | "MIXED";
  strength: "FORTE" | "MODERADO" | "FRACO";
  bullish_votes: number;
  bearish_votes: number;
  neutral_votes: number;
  total_votes: number;
  votes_detail: ConfluenceVote[];
};

// Advanced analysis (structure, regime, Wyckoff)
export type AdvancedAnalysisData = {
  market_structure?: {
    structure_type: string;
    confidence: number;
    [key: string]: unknown;
  };
  regime?: {
    type: string;
    strength: string;
    [key: string]: unknown;
  };
  wyckoff?: {
    phase: string;
    [key: string]: unknown;
  };
  final_recommendation?: {
    recommendation: string;
    score: number;
    stars: number;
    veto_active: boolean;
    [key: string]: unknown;
  };
  [key: string]: unknown;
};

export type StockIndicators = {
  rsi: number;
  mfi?: number;
  stochK?: number;
  stochD?: number;
  adx?: number;
  plusDI?: number;
  minusDI?: number;
  sma20: number;
  sma50: number;
  sma200?: number;
  ema9?: number;
  distSma20?: number;
  distSma200?: number;
  macd: number;
  macdSignal: number;
  macdHistogram: number;
  atr: number;
  volatility?: number;
  bbPosition?: number;
  bollingerUpper: number;
  bollingerMiddle: number;
  bollingerLower: number;
  volumeRatio?: number;
  obvTrend?: OBVTrendType;
  fibonacci?: FibonacciLevels;
  supports?: number[];
  resistances?: number[];
};

export type Verdict = {
  title: string;
  description: string;
  conviction: "FORTE" | "MODERADO" | "FRACO";
  recommendation: string;
  stars: number;
  trendStrength: "FORTE" | "MODERADO" | "FRACO";
  keyDrivers: string[];
  riskWarnings: string[];
  alignment: "ALIGNED" | "MOSTLY_ALIGNED" | "DIVERGENT" | "CONFLICTING";
  alignmentLabel: string;
};

export type StockAnalysisSummary = {
  score: number;
  stars: number;
  recommendation: Recommendation;
  confidence: number;
  trend: Trend;
  trendStrength: string;
  overallRisk: RiskLevel;
  riskFactors: string[];
  entry: number;
  target1: number;
  target2: number;
  stopLoss: number;
  riskReward: number;
  timeEstimate: string;
  signals: {
    bullish: string[];
    bearish: string[];
    neutral: string[];
  };
  categoryScores?: CategoryScores;
  verdict?: Verdict;
};

export type StockDetailResponse = {
  success: boolean;
  data: StockDetail | null;
  error?: string;
};

// ==========================================
// NOVOS TIPOS PARA PERFORMANCE
// ==========================================

// Basic stock data (fast loading)
export type StockBasic = {
  ticker: string;
  name: string;
  price: number;
  change: number;
  changePercent: number;
  sector: string;
  volume: number;
};

export type StockBasicResponse = {
  success: boolean;
  data: StockBasic[];
  totalStocks: number;
  hasMore: boolean;
  offset: number;
  limit: number;
  timestamp: string;
  error?: string;
};

// ==========================================
// NOVOS TIPOS API v5.0
// ==========================================

// Candlestick Patterns
export type CandlestickPatternType = "BULLISH" | "BEARISH" | "NEUTRAL";
export type CandlestickPatternStrength = "STRONG" | "MODERATE" | "WEAK";

export type CandlestickPattern = {
  name: string;
  description: string;
  type: CandlestickPatternType;
  strength: CandlestickPatternStrength;
  reliability: number;
};

// Fibonacci Levels
export type FibonacciLevels = {
  swingHigh: number;
  swingLow: number;
  fib0: number;
  fib236: number;
  fib382: number;
  fib500: number;
  fib618: number;
  fib786: number;
  fib100: number;
  fibExt1272: number;
  fibExt1618: number;
};

// Score categories
export type CategoryScores = {
  momentum: number;
  trend: number;
  volatility: number;
  volume: number;
  patterns: number;
};

// Divergence type
export type DivergenceType = "BULLISH" | "BEARISH" | "NONE";

// OBV trend type
export type OBVTrendType = "BULLISH" | "BEARISH" | "NEUTRAL";

// Risk type
export type RiskLevel = "CRÍTICO" | "ALTO" | "MÉDIO" | "MEDIO" | "BAIXO";

// Recommendation
export type Recommendation = "COMPRA" | "VENDA" | "AGUARDAR" | "EVITAR";

// Trend
export type Trend = "ALTA" | "BAIXA" | "LATERAL";

// Full on-demand analysis (API v5.0)
export type StockAnalyzed = {
  // Identification
  ticker: string;
  name: string;
  sector: string;
  valid: boolean;

  // Price and change
  price: number;
  return5d: number;
  return20d: number;

  // Score and recommendation
  score: number;
  stars: number;
  confidence: number;
  recommendation: Recommendation;
  riskLevel: RiskLevel;
  riskReward: number;
  timeEstimate: string;

  // Score categories
  categoryScores: CategoryScores;

  // Targets e stop
  target1: number;
  target2: number;
  stopLoss: number;

  // Computed fields for UI compatibility
  trend: Trend;
  overallRisk: RiskLevel;
  target1Percent: number;
  target2Percent: number;
  stopPercent: number;

  // Momentum indicators
  rsi: number;
  rsiDivergence: DivergenceType;
  mfi: number;
  stochK: number;
  stochD: number;

  // Trend indicators
  macd: number;
  macdSignal: number;
  macdHistogram: number;
  ema9: number;
  sma20: number;
  sma50: number;
  sma200: number;
  distSma20: number;
  distSma200: number;
  adx: number;
  plusDI: number;
  minusDI: number;

  // Volatility indicators
  atr: number;
  volatility: number;
  bbPosition: number;

  // Volume indicators
  volumeRatio: number;
  obvTrend: OBVTrendType;

  // Support/Resistance levels
  supports: number[];
  resistances: number[];
  fibonacci: FibonacciLevels;

  // Candlestick Patterns
  patterns: CandlestickPattern[];

  // Sinais
  bullishSignals: string[];
  bearishSignals: string[];
  neutralSignals: string[];
  riskFactors: string[];
};

// Pagination information
export type PaginationData = {
  page: number;
  pageSize: number;
  totalItems: number;
  totalPages: number;
  hasMore: boolean;
  startIndex: number;
  endIndex: number;
};

export type AnalyzeSelectedResponse = {
  success: boolean;
  data: StockAnalyzed[];
  pagination?: PaginationData;
  analyzedAt: string;
  totalAnalyzed: number;
  requestedSymbols?: string[];
  error?: string;
};

// AI analysis
export type AIAnalysisResult = {
  recomendacao: Recommendation;
  confianca: number;
  resumo: string;
  analise_tecnica: {
    tendencia: string;
    momentum: string;
    risco_correcao: string;
    volume: string;
  };
  setup_trade: {
    tipo: "SWING_TRADE" | "POSITION" | "NAO_OPERAR";
    entrada: number | null;
    alvo_1: number | null;
    alvo_2: number | null;
    stop_loss: number | null;
    tempo_estimado: string;
  };
  alertas: string[];
};

export type AIAnalysisBatchItem = {
  ticker: string;
  success: boolean;
  error?: string;
  calculatedAnalysis?: {
    score: number;
    recommendation: Recommendation;
    riskLevel: RiskLevel;
    riskFactors: string[];
  };
  aiAnalysis?: AIAnalysisResult;
  aiError?: string;
};

export type AIAnalysisBatchResponse = {
  success: boolean;
  data: AIAnalysisBatchItem[];
  analyzedAt: string;
  totalAnalyzed: number;
  error?: string;
};

// ==========================================
// UTILITIES AND HELPERS
// ==========================================

// Helper to convert snake_case to camelCase (for use with the API)
export type FibonacciLevelsRaw = {
  swing_high: number;
  swing_low: number;
  fib_0: number;
  fib_236: number;
  fib_382: number;
  fib_500: number;
  fib_618: number;
  fib_786: number;
  fib_100: number;
  fib_ext_1272: number;
  fib_ext_1618: number;
};

// Raw API response (snake_case)
export type StockAnalyzedRaw = {
  ticker: string;
  name: string;
  sector: string;
  valid: boolean;
  price: number;
  return5d: number;
  return20d: number;
  score: number;
  stars: number;
  confidence: number;
  recommendation: Recommendation;
  riskLevel: RiskLevel;
  riskReward: number;
  timeEstimate: string;
  categoryScores: CategoryScores;
  target1: number;
  target2: number;
  stopLoss: number;
  rsi: number;
  rsiDivergence: DivergenceType;
  mfi: number;
  stochK: number;
  stochD: number;
  macd: number;
  macdSignal: number;
  macdHistogram: number;
  ema9: number;
  sma20: number;
  sma50: number;
  sma200: number;
  distSma20: number;
  distSma200: number;
  adx: number;
  plusDI: number;
  minusDI: number;
  atr: number;
  volatility: number;
  bbPosition: number;
  volumeRatio: number;
  obvTrend: OBVTrendType;
  supports: number[];
  resistances: number[];
  fibonacci: FibonacciLevelsRaw;
  patterns: CandlestickPattern[];
  bullishSignals: string[];
  bearishSignals: string[];
  neutralSignals: string[];
  riskFactors: string[];
};

// Utility function to convert raw Fibonacci to typed
export const convertFibonacci = (raw: FibonacciLevelsRaw): FibonacciLevels => ({
  swingHigh: raw.swing_high,
  swingLow: raw.swing_low,
  fib0: raw.fib_0,
  fib236: raw.fib_236,
  fib382: raw.fib_382,
  fib500: raw.fib_500,
  fib618: raw.fib_618,
  fib786: raw.fib_786,
  fib100: raw.fib_100,
  fibExt1272: raw.fib_ext_1272,
  fibExt1618: raw.fib_ext_1618,
});

// Function to determine the trend based on the indicators
const determineTrend = (raw: StockAnalyzedRaw): Trend => {
  if (raw.macd > 0 && raw.sma20 > raw.sma50) return "ALTA";
  if (raw.macd < 0 && raw.sma20 < raw.sma50) return "BAIXA";
  return "LATERAL";
};

// Utility function to convert raw analysis to typed
export const convertStockAnalyzed = (raw: StockAnalyzedRaw): StockAnalyzed => {
  const target1Percent = ((raw.target1 - raw.price) / raw.price) * 100;
  const target2Percent = ((raw.target2 - raw.price) / raw.price) * 100;
  const stopPercent = ((raw.stopLoss - raw.price) / raw.price) * 100;

  return {
    ...raw,
    fibonacci: convertFibonacci(raw.fibonacci),
    trend: determineTrend(raw),
    overallRisk: raw.riskLevel,
    target1Percent,
    target2Percent,
    stopPercent,
  };
};

// Colors for each category score type
export const CATEGORY_SCORE_COLORS: Record<keyof CategoryScores, string> = {
  momentum: "#8B5CF6",
  trend: "#3B82F6",
  volatility: "#F59E0B",
  volume: "#10B981",
  patterns: "#EC4899",
};

// Labels for each category
export const CATEGORY_LABELS: Record<keyof CategoryScores, string> = {
  momentum: "Momentum",
  trend: "Tendência",
  volatility: "Volatilidade",
  volume: "Volume",
  patterns: "Padrões",
};
