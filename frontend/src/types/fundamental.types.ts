/**
 * Types for Fundamental Analysis
 */

// ============================================
// DADOS FUNDAMENTALISTAS
// ============================================

/**
 * Valuation Metrics
 */
export type FundamentalValuation = {
  peRatio: number | null; // P/L (trailing)
  forwardPe: number | null; // P/L (forward)
  pbRatio: number | null; // P/VP
  evEbitda: number | null; // EV/EBITDA
  psr: number | null; // Price to Sales
  dividendYield: number | null; // DY (percentual)
  payoutRatio: number | null; // Payout (percentual)
};

/**
 * Profitability Metrics
 */
export type FundamentalProfitability = {
  roe: number | null; // ROE (percentual)
  roa: number | null; // ROA (percentual)
  profitMargin: number | null; // Net Margin (percentage)
  operatingMargin: number | null; // Margem Operacional (percentual)
  ebitdaMargin: number | null; // Margem EBITDA (percentual)
  grossMargin: number | null; // Margem Bruta (percentual)
};

/**
 * Debt Metrics
 */
export type FundamentalDebt = {
  debtToEquity: number | null; // Debt/Equity (percentage)
  totalDebt: number | null; // Total Debt (millions R$)
  totalCash: number | null; // Cash (millions R$)
  netDebt: number | null; // Net Debt (millions R$)
  currentRatio: number | null; // Liquidez Corrente
  quickRatio: number | null; // Liquidez Seca
};

/**
 * Growth Metrics
 */
export type FundamentalGrowth = {
  revenueGrowth: number | null; // Crescimento Receita YoY (percentual)
  earningsGrowth: number | null; // Crescimento Lucro YoY (percentual)
};

/**
 * Metadados
 */
export type FundamentalMeta = {
  beta: number | null;
  employees: number | null;
  bookValue: number | null; // Book value per share
  marketCap: number | null; // Market Cap (millions R$)
};

// ============================================
// SCORES
// ============================================

/**
 * Scores by category (0-100)
 */
export type FundamentalScores = {
  valuation: number; // Valuation score
  profitability: number; // Profitability score
  debt: number; // Debt score (100 = low)
  growth: number; // Growth score
  total: number; // Score total ponderado
};

// ============================================
// FLAGS
// ============================================

/**
 * Flag colors
 */
export type FlagColor = "green" | "yellow" | "red";

/**
 * Flag codes
 */
export type FundamentalFlagCode =
  | "QUALITY"
  | "UNDERVALUED"
  | "HIGH_DIVIDEND"
  | "VALUE_TRAP"
  | "DIVIDEND_TRAP"
  | "HIGH_LEVERAGE"
  | "GROWTH_EXPENSIVE"
  | "NEGATIVE_EQUITY"
  | "LOW_LIQUIDITY";

/**
 * Fundamental alert flag
 */
export type FundamentalFlag = {
  code: FundamentalFlagCode;
  name: string;
  description: string;
  color: FlagColor;
  emoji: string;
};

// ============================================
// INTERPRETATION
// ============================================

/**
 * Textual interpretation of the score
 */
export type FundamentalInterpretation =
  | "Muito Atrativo"
  | "Atrativo"
  | "Neutro"
  | "Caro"
  | "Muito Caro";

// ============================================
// RESPOSTA DA API
// ============================================

/**
 * Full fundamental analysis data
 */
export type FundamentalData = {
  ticker: string;
  name: string;
  sector: string | null;
  industry: string | null;

  valuation: FundamentalValuation;
  profitability: FundamentalProfitability;
  debt: FundamentalDebt;
  growth: FundamentalGrowth;
  meta: FundamentalMeta;

  scores: FundamentalScores;
  flags: FundamentalFlag[];
  interpretation: FundamentalInterpretation;
};

/**
 * Response from the fundamental analysis API
 */
export type FundamentalAnalysisResponse = {
  success: boolean;
  data?: FundamentalData;
  error?: string;
  code?: string;
  analyzedAt?: string;
};

// ============================================
// HELPERS
// ============================================

/**
 * Checks whether an indicator is positive (good)
 */
export const isPositiveIndicator = (
  indicator: "pe" | "pb" | "evEbitda" | "roe" | "roa" | "debt" | "dy",
  value: number | null,
): boolean => {
  if (value === null) return false;

  switch (indicator) {
    case "pe":
      return value > 0 && value <= 12;
    case "pb":
      return value > 0 && value <= 1.5;
    case "evEbitda":
      return value > 0 && value <= 8;
    case "roe":
      return value >= 15;
    case "roa":
      return value >= 5;
    case "debt":
      return value < 100;
    case "dy":
      return value >= 4;
    default:
      return false;
  }
};

/**
 * Returns color based on the score
 */
export const getScoreColor = (score: number): string => {
  if (score >= 75) return "text-green-400";
  if (score >= 50) return "text-yellow-400";
  if (score >= 25) return "text-orange-400";
  return "text-red-400";
};

/**
 * Returns background color based on the score
 */
export const getScoreBgColor = (score: number): string => {
  if (score >= 75) return "bg-green-500/20";
  if (score >= 50) return "bg-yellow-500/20";
  if (score >= 25) return "bg-orange-500/20";
  return "bg-red-500/20";
};

/**
 * Returns the flag color
 */
export const getFlagColorClass = (color: FlagColor): string => {
  switch (color) {
    case "green":
      return "bg-green-500/20 text-green-400 border-green-500/30";
    case "yellow":
      return "bg-yellow-500/20 text-yellow-400 border-yellow-500/30";
    case "red":
      return "bg-red-500/20 text-red-400 border-red-500/30";
    default:
      return "bg-gray-500/20 text-gray-400 border-gray-500/30";
  }
};

/**
 * Formats a number for display
 */
export const formatFundamentalValue = (
  value: number | null,
  type: "percent" | "ratio" | "money" | "number" = "number",
): string => {
  if (value === null || value === undefined) return "N/A";

  switch (type) {
    case "percent":
      return `${value.toFixed(1)}%`;
    case "ratio":
      return value.toFixed(2);
    case "money":
      if (value >= 1000) {
        return `R$ ${(value / 1000).toFixed(1)}B`;
      }
      return `R$ ${value.toFixed(0)}M`;
    case "number":
    default:
      return value.toLocaleString("pt-BR");
  }
};
