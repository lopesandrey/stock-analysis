/**
 * Simulator API Client
 *
 * Endpoints for the stock buy and sell simulator.
 * Uses axiosClient with automatic authentication interceptors.
 */

import { axiosClient } from "@/services/http";
import type {
  CreatePortfolioRequest,
  UpdatePortfolioRequest,
  CreateTradeRequest,
  ListTradesParams,
  PortfolioResponse,
  PortfolioListResponse,
  TradeResponse,
  TradeListResponse,
  PositionListResponse,
  PortfolioSummaryResponse,
  RealizedTradeListResponse,
  DeleteResponse,
} from "@/types";

export const simulatorApi = {
  // ==========================================
  // PORTFOLIOS
  // ==========================================

  /**
   * Lists all simulation portfolios
   */
  listPortfolios: async (): Promise<PortfolioListResponse> => {
    const { data } = await axiosClient.get<PortfolioListResponse>(
      "/simulator/portfolios",
    );
    return data;
  },

  /**
   * Creates a new simulation portfolio
   */
  createPortfolio: async (
    payload: CreatePortfolioRequest,
  ): Promise<PortfolioResponse> => {
    const { data } = await axiosClient.post<PortfolioResponse>(
      "/simulator/portfolios",
      payload,
    );
    return data;
  },

  /**
   * Updates an existing portfolio
   */
  updatePortfolio: async (
    portfolioId: string,
    payload: UpdatePortfolioRequest,
  ): Promise<PortfolioResponse> => {
    const { data } = await axiosClient.put<PortfolioResponse>(
      `/simulator/portfolios/${portfolioId}`,
      payload,
    );
    return data;
  },

  /**
   * Removes a portfolio and all its trades
   */
  deletePortfolio: async (portfolioId: string): Promise<DeleteResponse> => {
    const { data } = await axiosClient.delete<DeleteResponse>(
      `/simulator/portfolios/${portfolioId}`,
    );
    return data;
  },

  // ==========================================
  // TRADES
  // ==========================================

  /**
   * Lists trades of a portfolio
   */
  listTrades: async (
    portfolioId: string,
    params: ListTradesParams = {},
  ): Promise<TradeListResponse> => {
    const { data } = await axiosClient.get<TradeListResponse>(
      `/simulator/portfolios/${portfolioId}/trades`,
      {
        params: {
          ticker: params.ticker,
          tradeType: params.tradeType,
          limit: params.limit,
        },
      },
    );
    return data;
  },

  /**
   * Records a new buy or sell trade
   */
  createTrade: async (
    portfolioId: string,
    payload: CreateTradeRequest,
  ): Promise<TradeResponse> => {
    const { data } = await axiosClient.post<TradeResponse>(
      `/simulator/portfolios/${portfolioId}/trades`,
      payload,
    );
    return data;
  },

  /**
   * Removes a trade
   */
  deleteTrade: async (tradeId: string): Promise<DeleteResponse> => {
    const { data } = await axiosClient.delete<DeleteResponse>(
      `/simulator/trades/${tradeId}`,
    );
    return data;
  },

  // ==========================================
  // POSITIONS & SUMMARY
  // ==========================================

  /**
   * Returns current positions of a portfolio with P&L
   */
  getPositions: async (portfolioId: string): Promise<PositionListResponse> => {
    const { data } = await axiosClient.get<PositionListResponse>(
      `/simulator/portfolios/${portfolioId}/positions`,
    );
    return data;
  },

  /**
   * Returns the consolidated summary of a portfolio
   */
  getPortfolioSummary: async (
    portfolioId: string,
  ): Promise<PortfolioSummaryResponse> => {
    const { data } = await axiosClient.get<PortfolioSummaryResponse>(
      `/simulator/portfolios/${portfolioId}/summary`,
    );
    return data;
  },

  /**
   * Returns completed sell trades with P&L
   */
  getRealizedTrades: async (
    portfolioId: string,
  ): Promise<RealizedTradeListResponse> => {
    const { data } = await axiosClient.get<RealizedTradeListResponse>(
      `/simulator/portfolios/${portfolioId}/realized`,
    );
    return data;
  },

};

export default simulatorApi;
