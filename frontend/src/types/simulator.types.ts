/**
 * Types for the Stock Buy and Sell Simulator
 */

// ==========================================
// ENUMS E TIPOS BASE
// ==========================================

type TradeType = "BUY" | "SELL";

// ==========================================
// MODELOS DE DADOS
// ==========================================

type Portfolio = {
  id: string;
  name: string;
  description: string | null;
  initialCapital: number;
  createdAt: string;
  updatedAt: string;
};

type Trade = {
  id: string;
  portfolioId: string;
  ticker: string;
  tradeType: TradeType;
  quantity: number;
  price: number;
  totalValue: number;
  fees: number;
  notes: string | null;
  executedAt: string;
  createdAt: string;
};

type Position = {
  portfolioId: string;
  ticker: string;
  quantity: number;
  avgPrice: number;
  totalInvested: number;
};

type PositionWithPL = {
  ticker: string;
  quantity: number;
  avgPrice: number;
  currentPrice: number;
  totalInvested: number;
  currentValue: number;
  profitLoss: number;
  profitLossPercent: number;
};

type PortfolioSummaryData = {
  totalInvested: number;
  currentValue: number;
  cashBalance: number;
  totalEquity: number;
  totalProfitLoss: number;
  totalProfitLossPercent: number;
  realizedProfitLoss: number;
  totalFeesPaid: number;
  totalTrades: number;
  winningTrades: number;
  losingTrades: number;
  winRate: number;
};

type PortfolioSummary = {
  portfolio: Portfolio;
  positions: PositionWithPL[];
  summary: PortfolioSummaryData;
  updatedAt: string;
};

type RealizedTrade = {
  trade_id: string;
  ticker: string;
  quantity: number;
  sell_price: number;
  avg_buy_price: number;
  profit_loss: number;
  executed_at: string;
};

// ==========================================
// REQUESTS
// ==========================================

type CreatePortfolioRequest = {
  name: string;
  description?: string;
  initialCapital: number;
};

type UpdatePortfolioRequest = {
  name?: string;
  description?: string;
  initialCapital?: number;
};

type CreateTradeRequest = {
  ticker: string;
  tradeType: TradeType;
  quantity: number;
  price: number;
  fees?: number;
  notes?: string;
  executedAt?: string;
  validateFunds?: boolean;
};

type ListTradesParams = {
  ticker?: string;
  tradeType?: TradeType;
  limit?: number;
};

// ==========================================
// RESPONSES
// ==========================================

type ApiResponse<T> = {
  success: boolean;
  data?: T;
  error?: string;
  code?: string;
};

type ListResponse<T> = ApiResponse<T[]> & {
  total?: number;
};

type PortfolioResponse = ApiResponse<Portfolio>;

type PortfolioListResponse = ListResponse<Portfolio>;

type TradeResponse = ApiResponse<Trade>;

type TradeListResponse = ListResponse<Trade>;

type PositionListResponse = ListResponse<PositionWithPL> & {
  updatedAt?: string;
};

type PortfolioSummaryResponse = ApiResponse<PortfolioSummary>;

type ValidateTickerResponse = ApiResponse<{
  ticker: string;
  valid: boolean;
  currentPrice: number | null;
}>;

type CurrentPriceResponse = ApiResponse<{
  ticker: string;
  price: number;
  updatedAt: string;
}>;

type DeleteResponse = ApiResponse<null> & {
  message?: string;
};

type RealizedTradeListResponse = ListResponse<RealizedTrade>;

// ==========================================
// EXPORTS
// ==========================================

export type {
  TradeType,
  Portfolio,
  Trade,
  Position,
  PositionWithPL,
  PortfolioSummaryData,
  PortfolioSummary,
  RealizedTrade,
  CreatePortfolioRequest,
  UpdatePortfolioRequest,
  CreateTradeRequest,
  ListTradesParams,
  ApiResponse,
  ListResponse,
  PortfolioResponse,
  PortfolioListResponse,
  TradeResponse,
  TradeListResponse,
  PositionListResponse,
  PortfolioSummaryResponse,
  RealizedTradeListResponse,
  ValidateTickerResponse,
  CurrentPriceResponse,
  DeleteResponse,
};
