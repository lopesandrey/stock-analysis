import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { stockApi } from "@/services/api/stockApi";
import type { OpportunityResponse, ScannerStatsResponse } from "@/types/scanner.types";

const SCANNER_KEYS = {
  all: ["scanner"],
  opportunities: (params?: Record<string, unknown>) =>
    [...SCANNER_KEYS.all, "opportunities", params ?? {}] as const,
  stats: () => [...SCANNER_KEYS.all, "stats"] as const,
};

export const useScanner = (params?: {
  limit?: number;
  type?: string;
  sector?: string;
  min_score?: number;
}) => {
  const queryClient = useQueryClient();

  const query = useQuery<OpportunityResponse, Error>({
    queryKey: SCANNER_KEYS.opportunities(params as Record<string, unknown>),
    queryFn: () => stockApi.getScannerOpportunities(params),
    refetchInterval: 60_000,
    staleTime: 30_000,
  });

  const statsQuery = useQuery<ScannerStatsResponse, Error>({
    queryKey: SCANNER_KEYS.stats(),
    queryFn: () => stockApi.getScannerStats(),
    refetchInterval: 30_000,
    staleTime: 15_000,
  });

  const dismissMutation = useMutation({
    mutationFn: (id: number) => stockApi.dismissOpportunity(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: SCANNER_KEYS.all });
    },
  });

  const clickMutation = useMutation({
    mutationFn: (id: number) => stockApi.clickOpportunity(id),
  });

  const triggerMutation = useMutation({
    mutationFn: () => stockApi.triggerScan(),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: SCANNER_KEYS.all });
    },
  });

  return {
    opportunities: query.data?.data ?? [],
    total: query.data?.total ?? 0,
    isLoading: query.isLoading,
    error: query.error,
    refetch: query.refetch,
    dismiss: dismissMutation.mutate,
    trackClick: clickMutation.mutate,
    scannerRunning: statsQuery.data?.data?.scanner_running ?? false,
    scannerLastCycle: statsQuery.data?.data?.scanner_last_cycle ?? null,
    triggerScan: triggerMutation.mutate,
    isTriggerLoading: triggerMutation.isPending,
  };
};
