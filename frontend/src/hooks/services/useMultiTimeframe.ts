import { useQuery } from "@tanstack/react-query";
import { stockApi } from "@/services/api";
import type { MultiTimeframeResponse } from "@/components/MultiTimeframePanel/MultiTimeframePanel.types";

export const useMultiTimeframe = (ticker: string, enabled: boolean = true, interval?: string) => {
  return useQuery<MultiTimeframeResponse, Error>({
    queryKey: ["multi-timeframe", ticker, interval],
    queryFn: () => stockApi.getMultiTimeframe(ticker, interval),
    enabled: enabled && Boolean(ticker),
    staleTime: 5 * 60 * 1000,
  });
};
