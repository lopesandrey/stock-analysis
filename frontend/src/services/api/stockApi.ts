/**
 * Stock API Client
 *
 * Endpoints for fetching stock data, technical analysis and AI.
 * Uses axiosClient with automatic authentication interceptors.
 */

import { axiosClient } from "@/services/http";
import type {
  StockDetailResponse,
  StockBasicResponse,
  AnalyzeSelectedResponse,
  AIAnalysisBatchResponse,
  TimeframeInterval,
} from "@/types";
import type { OpportunityResponse, ScannerStatsResponse } from "@/types/scanner.types";

// ==========================================
// TIPOS DE RESPOSTA DA IA
// ==========================================

export type AIRecommendation = "COMPRA" | "VENDA" | "AGUARDAR" | "EVITAR";
export type AlertType = "RISCO" | "OPORTUNIDADE" | "ATENCAO";
export type PositionSize =
  | "FULL"
  | "PARCIAL_75"
  | "PARCIAL_50"
  | "PARCIAL_25"
  | "NAO_OPERAR";
export type TradeType = "SWING_TRADE" | "POSITION" | "NAO_OPERAR";
export type ImportanceLevel = "ALTA" | "MEDIA" | "BAIXA";
export type RiskLevelAI = "ALTO" | "MEDIO" | "BAIXO";

export type AIAnalysisDeep = {
  estrutura_mercado?: {
    avaliacao: string;
    importancia: ImportanceLevel;
  };
  wyckoff?: {
    fase_interpretada: string;
    eventos_relevantes: string[];
    implicacao: string;
  };
  regime?: {
    avaliacao: string;
    alinhado: boolean;
  };
  liquidez?: {
    nivel_risco: RiskLevelAI;
    zonas_atencao: string[];
  };
  divergencias?: {
    detectadas: boolean;
    interpretacao: string;
  };
  confluencias?: {
    positivas: string[];
    negativas: string[];
  };
};

export type AISetupTrade = {
  tipo: TradeType;
  entrada_ideal?: { min: number; max: number };
  entrada_agressiva?: number | null;
  alvo_1?: { valor: number; potencial_pct: number } | null;
  alvo_2?: { valor: number; potencial_pct: number } | null;
  stop_loss?: { valor: number; risco_pct: number };
  risco_recompensa?: number;
  tempo_estimado?: string;
  tamanho_posicao?: PositionSize;
};

export type AICriticalAlert = {
  tipo: AlertType;
  mensagem: string;
};

export type AIScenarios = {
  bullish?: { gatilho: string; alvo: string };
  bearish?: { gatilho: string; alvo: string };
};

export type AIAnalysisContent = {
  recomendacao: AIRecommendation;
  confianca: number;
  concordancia_sistema?: boolean;
  justificativa_discordancia?: string | null;
  analise_aprofundada?: AIAnalysisDeep;
  setup_trade?: AISetupTrade;
  alertas_criticos?: AICriticalAlert[];
  cenarios?: AIScenarios;
  resumo_executivo?: string;
  raciocinio?: string;
  dados_chave?: Array<{indicador: string; valor: string; interpretacao: string}>;
  // Legacy fields for compatibility
  resumo?: string;
  analise_tecnica?: {
    tendencia: string;
    momentum: string;
    risco_correcao: string;
    volume: string;
  };
  alertas?: string[];
  // Integrated fundamental analysis
  fundamentalista?: {
    avaliacao?: string;
    pontos_fortes?: string[];
    riscos?: string[];
    alinhamento_tecnico?: boolean | null;
  };
  // Impact of news on the analysis
  noticias_impacto?: {
    sentimento_geral?: string;
    eventos_relevantes?: string[];
    impacto_na_analise?: string;
    ajuste_confianca?: number;
  };
};

export type FinalRecommendation = {
  recommendation: string;
  confidence: string;
  score: number;
  stars: number;
  confluence_count: number;
  risk_count: number;
  override_note?: string;
};

export type CalculatedAnalysis = {
  score: number;
  advancedScore?: number;
  recommendation: string;
  finalRecommendation?: FinalRecommendation;
  riskLevel: string;
  confidence?: number;
  riskFactors?: string[];
  confluenceFactors?: string[];
  advancedRiskFactors?: string[];
  tradeSuggestion?: {
    action: string;
    entry_zone: [number, number];
    targets: number[];
    stop_loss: number;
    risk_reward: number;
    position_size: string;
    confidence: string;
  };
  structureType?: string;
  wyckoffPhase?: string;
  regimeType?: string;
};

export type AIAnalysisResponse = {
  success: boolean;
  data?: {
    ticker: string;
    calculatedAnalysis: CalculatedAnalysis;
    aiAnalysis?: AIAnalysisContent;
    aiError?: string;
    prompt?: string;
    promptUsed?: string;
    promptLength?: number;
    debugPrompt?: string;
  };
  analyzedAt?: string;
  error?: string;
};

export type GetStocksBasicParams = {
  search?: string;
  limit?: number;
  offset?: number;
};

// ==========================================
// API METHODS
// ==========================================

export const stockApi = {
  // ==========================================
  // ENDPOINTS PARA PERFORMANCE (NOVOS)
  // ==========================================

  /**
   * Fetches basic stock data (fast loading).
   * Does not compute technical indicators.
   *
   * @param params.search - Search term (ticker or name)
   * @param params.limit - Results limit (default: 25, max: 100)
   */
  getStocksBasic: async (
    params: GetStocksBasicParams = {},
  ): Promise<StockBasicResponse> => {
    const { data } = await axiosClient.get<StockBasicResponse>(
      "/stocks-basic",
      {
        params: {
          search: params.search,
          limit: params.limit,
          offset: params.offset,
        },
      },
    );
    return data;
  },

  /**
   * Analyzes selected stocks with full technical indicators.
   * POST with list of symbols, pagination, and optional interval.
   *
   * @param params.symbols - List of stock symbols to analyze
   * @param params.page - Current page (default: 1)
   * @param params.pageSize - Page size (default: 10, max: 10)
   * @param params.interval - Timeframe interval: "15m", "1h", or "1d" (default: "1d")
   */
  analyzeSelected: async (params: {
    symbols: string[];
    page?: number;
    pageSize?: number;
    interval?: TimeframeInterval;
  }): Promise<AnalyzeSelectedResponse> => {
    const { data } = await axiosClient.post<AnalyzeSelectedResponse>(
      "/analyze-selected",
      {
        symbols: params.symbols,
        page: params.page || 1,
        pageSize: params.pageSize || 10,
        interval: params.interval || "1d",
      },
      { timeout: 120000 },
    );
    return data;
  },

  /**
   * AI analysis for multiple stocks.
   * POST with a list of symbols (maximum 5).
   */
  getAIAnalysisBatch: async (
    symbols: string[],
  ): Promise<AIAnalysisBatchResponse> => {
    const { data } = await axiosClient.post<AIAnalysisBatchResponse>(
      "/ai-analysis-batch",
      { symbols },
    );
    return data;
  },

  // ==========================================
  // ENDPOINTS LEGADOS
  // ==========================================

  /**
   * Fetches detailed stock data with technical analysis.
   *
   * @param ticker - Stock symbol (e.g., "PETR4")
   * @param interval - Timeframe interval: "15m", "1h", or "1d" (default: "1d")
   */
  getStockDetail: async (
    ticker: string,
    interval?: TimeframeInterval,
  ): Promise<StockDetailResponse> => {
    const { data } = await axiosClient.get<StockDetailResponse>(
      `/stock/${ticker}`,
      {
        params: interval ? { interval } : undefined,
      },
    );
    return data;
  },

  getAIAnalysis: async (ticker: string): Promise<AIAnalysisResponse> => {
    const { data } = await axiosClient.get<AIAnalysisResponse>(
      `/ai-analysis/${ticker}`,
    );
    return data;
  },

  /**
   * Fetches fundamental data for a stock.
   *
   * @param ticker - Stock symbol (e.g., "PETR4")
   */
  getFundamental: async (ticker: string) => {
    const { data } = await axiosClient.get(`/stock/${ticker}/fundamental`);
    return data;
  },

  /**
   * Fetches statistics for the performance dashboard (backtesting).
   */
  getDashboard: async () => {
    const { data } = await axiosClient.get("/backtesting/dashboard");
    return data;
  },

  /**
   * Checks pending recommendations, filling in actual returns.
   */
  verifyRecommendations: async () => {
    const { data } = await axiosClient.post("/backtesting/verify");
    return data;
  },

  /**
   * Fetches multi-timeframe analysis (15m, 1h, 1d) for a stock.
   */
  getMultiTimeframe: async (ticker: string, interval?: string) => {
    const { data } = await axiosClient.get(`/stock/${ticker}/multi-timeframe`, {
      params: interval ? { interval } : undefined,
    });
    return data;
  },

  // ==========================================
  // SCANNER DE OPORTUNIDADES
  // ==========================================

  /**
   * Fetches active scanner opportunities, ranked by effective_score.
   */
  getScannerOpportunities: async (params?: {
    limit?: number;
    type?: string;
    sector?: string;
    min_score?: number;
  }): Promise<OpportunityResponse> => {
    const { data } = await axiosClient.get<OpportunityResponse>(
      "/scanner/opportunities",
      { params },
    );
    return data;
  },

  /**
   * Dismiss (hide) an opportunity.
   */
  dismissOpportunity: async (id: number): Promise<{ success: boolean }> => {
    const { data } = await axiosClient.post(`/scanner/opportunities/${id}/dismiss`);
    return data;
  },

  /**
   * Records a click on an opportunity.
   */
  clickOpportunity: async (id: number): Promise<{ success: boolean }> => {
    const { data } = await axiosClient.post(`/scanner/opportunities/${id}/click`);
    return data;
  },

  /**
   * Fetches scanner statistics.
   */
  getScannerStats: async (): Promise<ScannerStatsResponse> => {
    const { data } = await axiosClient.get<ScannerStatsResponse>("/scanner/stats");
    return data;
  },

  /**
   * Trigger manual scan cycle.
   */
  triggerScan: async (): Promise<{ success: boolean; message?: string; error?: string }> => {
    const { data } = await axiosClient.post("/scanner/trigger");
    return data;
  },
};

export default stockApi;
