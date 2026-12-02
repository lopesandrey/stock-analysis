/**
 * Hooks for the Stock Buy and Sell Simulator
 */

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { simulatorApi } from "@/services/api";
import type {
  Portfolio,
  PortfolioSummary,
  Trade,
  PositionWithPL,
  RealizedTrade,
  CreatePortfolioRequest,
  UpdatePortfolioRequest,
  CreateTradeRequest,
  PortfolioListResponse,
  PortfolioResponse,
  PortfolioSummaryResponse,
  TradeListResponse,
  PositionListResponse,
  RealizedTradeListResponse,
} from "@/types";

// ==========================================
// QUERY KEYS
// ==========================================

const SIMULATOR_KEYS = {
  all: ["simulator"] as const,
  portfolios: () => [...SIMULATOR_KEYS.all, "portfolios"] as const,
  portfolio: (id: string) => [...SIMULATOR_KEYS.portfolios(), id] as const,
  trades: (portfolioId: string) =>
    [...SIMULATOR_KEYS.portfolio(portfolioId), "trades"] as const,
  positions: (portfolioId: string) =>
    [...SIMULATOR_KEYS.portfolio(portfolioId), "positions"] as const,
  summary: (portfolioId: string) =>
    [...SIMULATOR_KEYS.portfolio(portfolioId), "summary"] as const,
  realized: (portfolioId: string) =>
    [...SIMULATOR_KEYS.portfolio(portfolioId), "realized"] as const,
};

// ==========================================
// PORTFOLIO HOOKS
// ==========================================

type UseListPortfoliosOptions = {
  enabled?: boolean;
};

export const useListPortfolios = (options: UseListPortfoliosOptions = {}) => {
  const { enabled = true } = options;

  return useQuery<PortfolioListResponse, Error, Portfolio[]>({
    queryKey: SIMULATOR_KEYS.portfolios(),
    queryFn: () => simulatorApi.listPortfolios(),
    select: (response) => response.data || [],
    enabled,
    staleTime: 30 * 1000, // 30 segundos
  });
};

type UseCreatePortfolioOptions = {
  onSuccess?: (portfolio: Portfolio) => void;
  onError?: (error: Error) => void;
};

export const useCreatePortfolio = (options: UseCreatePortfolioOptions = {}) => {
  const { onSuccess, onError } = options;
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: CreatePortfolioRequest) =>
      simulatorApi.createPortfolio(data),
    onSuccess: (response) => {
      queryClient.invalidateQueries({ queryKey: SIMULATOR_KEYS.portfolios() });
      if (response.data && onSuccess) {
        onSuccess(response.data);
      }
    },
    onError,
  });
};

type UseDeletePortfolioOptions = {
  onSuccess?: () => void;
  onError?: (error: Error) => void;
};

type UseUpdatePortfolioParams = {
  portfolioId: string;
};

type UseUpdatePortfolioOptions = {
  onSuccess?: (portfolio: Portfolio) => void;
  onError?: (error: Error) => void;
};

export const useUpdatePortfolio = (
  params: UseUpdatePortfolioParams,
  options: UseUpdatePortfolioOptions = {},
) => {
  const { portfolioId } = params;
  const { onSuccess, onError } = options;
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: UpdatePortfolioRequest) =>
      simulatorApi.updatePortfolio(portfolioId, data),
    onSuccess: (response) => {
      queryClient.invalidateQueries({ queryKey: SIMULATOR_KEYS.portfolios() });
      queryClient.invalidateQueries({
        queryKey: SIMULATOR_KEYS.summary(portfolioId),
      });
      if (response.data && onSuccess) {
        onSuccess(response.data);
      }
    },
    onError,
  });
};

export const useDeletePortfolio = (options: UseDeletePortfolioOptions = {}) => {
  const { onSuccess, onError } = options;
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (portfolioId: string) =>
      simulatorApi.deletePortfolio(portfolioId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: SIMULATOR_KEYS.portfolios() });
      if (onSuccess) {
        onSuccess();
      }
    },
    onError,
  });
};

// ==========================================
// TRADE HOOKS
// ==========================================

type UseListTradesParams = {
  portfolioId: string;
  ticker?: string;
};

type UseListTradesOptions = {
  enabled?: boolean;
};

export const useListTrades = (
  params: UseListTradesParams,
  options: UseListTradesOptions = {},
) => {
  const { portfolioId, ticker } = params;
  const { enabled = true } = options;

  return useQuery<TradeListResponse, Error, Trade[]>({
    queryKey: [...SIMULATOR_KEYS.trades(portfolioId), ticker],
    queryFn: () => simulatorApi.listTrades(portfolioId, { ticker }),
    select: (response) => response.data || [],
    enabled: enabled && Boolean(portfolioId),
    staleTime: 30 * 1000,
  });
};

type UseCreateTradeParams = {
  portfolioId: string;
};

type UseCreateTradeOptions = {
  onSuccess?: (trade: Trade) => void;
  onError?: (error: Error) => void;
};

export const useCreateTrade = (
  params: UseCreateTradeParams,
  options: UseCreateTradeOptions = {},
) => {
  const { portfolioId } = params;
  const { onSuccess, onError } = options;
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: CreateTradeRequest) =>
      simulatorApi.createTrade(portfolioId, data),
    onSuccess: (response) => {
      // Invalida trades, positions e summary
      queryClient.invalidateQueries({
        queryKey: SIMULATOR_KEYS.trades(portfolioId),
      });
      queryClient.invalidateQueries({
        queryKey: SIMULATOR_KEYS.positions(portfolioId),
      });
      queryClient.invalidateQueries({
        queryKey: SIMULATOR_KEYS.summary(portfolioId),
      });

      if (response.data && onSuccess) {
        onSuccess(response.data);
      }
    },
    onError,
  });
};

type UseDeleteTradeOptions = {
  portfolioId: string;
  onSuccess?: () => void;
  onError?: (error: Error) => void;
};

export const useDeleteTrade = (options: UseDeleteTradeOptions) => {
  const { portfolioId, onSuccess, onError } = options;
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (tradeId: string) => simulatorApi.deleteTrade(tradeId),
    onSuccess: () => {
      queryClient.invalidateQueries({
        queryKey: SIMULATOR_KEYS.trades(portfolioId),
      });
      queryClient.invalidateQueries({
        queryKey: SIMULATOR_KEYS.positions(portfolioId),
      });
      queryClient.invalidateQueries({
        queryKey: SIMULATOR_KEYS.summary(portfolioId),
      });

      if (onSuccess) {
        onSuccess();
      }
    },
    onError,
  });
};

// ==========================================
// POSITIONS & SUMMARY HOOKS
// ==========================================

type UseGetPositionsParams = {
  portfolioId: string;
};

type UseGetPositionsOptions = {
  enabled?: boolean;
  refetchInterval?: number;
};

export const useGetPositions = (
  params: UseGetPositionsParams,
  options: UseGetPositionsOptions = {},
) => {
  const { portfolioId } = params;
  const { enabled = true, refetchInterval } = options;

  return useQuery<PositionListResponse, Error, PositionWithPL[]>({
    queryKey: SIMULATOR_KEYS.positions(portfolioId),
    queryFn: () => simulatorApi.getPositions(portfolioId),
    select: (response) => response.data || [],
    enabled: enabled && Boolean(portfolioId),
    refetchInterval,
    staleTime: 60 * 1000, // 1 minuto
  });
};

type UseGetPortfolioSummaryParams = {
  portfolioId: string;
};

type UseGetPortfolioSummaryOptions = {
  enabled?: boolean;
  refetchInterval?: number;
};

export const useGetPortfolioSummary = (
  params: UseGetPortfolioSummaryParams,
  options: UseGetPortfolioSummaryOptions = {},
) => {
  const { portfolioId } = params;
  const { enabled = true, refetchInterval } = options;

  return useQuery<PortfolioSummaryResponse, Error, PortfolioSummary | null>({
    queryKey: SIMULATOR_KEYS.summary(portfolioId),
    queryFn: () => simulatorApi.getPortfolioSummary(portfolioId),
    select: (response) => response.data || null,
    enabled: enabled && Boolean(portfolioId),
    refetchInterval,
    staleTime: 60 * 1000,
  });
};

// ==========================================
// REALIZED TRADES HOOK
// ==========================================

type UseGetRealizedTradesParams = {
  portfolioId: string;
};

type UseGetRealizedTradesOptions = {
  enabled?: boolean;
};

export const useGetRealizedTrades = (
  params: UseGetRealizedTradesParams,
  options: UseGetRealizedTradesOptions = {},
) => {
  const { portfolioId } = params;
  const { enabled = true } = options;

  return useQuery<RealizedTradeListResponse, Error, RealizedTrade[]>({
    queryKey: SIMULATOR_KEYS.realized(portfolioId),
    queryFn: () => simulatorApi.getRealizedTrades(portfolioId),
    select: (response) => response.data || [],
    enabled: enabled && Boolean(portfolioId),
    staleTime: 60 * 1000,
  });
};
