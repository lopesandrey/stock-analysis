import { useQuery } from "@tanstack/react-query";
import { stockApi } from "@/services/api";
import type { StockDetailResponse, TimeframeInterval } from "@/types";

type UseGetStockDetailParams = {
  ticker: string;
  interval?: TimeframeInterval;
};

type UseGetStockDetailOptions = {
  enabled?: boolean;
  refetchInterval?: number;
};

export const useGetStockDetail = (
  params: UseGetStockDetailParams,
  options: UseGetStockDetailOptions = {},
) => {
  const { ticker, interval } = params;
  const { enabled = true, refetchInterval } = options;

  return useQuery<StockDetailResponse, Error>({
    queryKey: ["stock-detail", ticker, interval],
    queryFn: () => stockApi.getStockDetail(ticker, interval),
    enabled: enabled && Boolean(ticker),
    refetchInterval,
    staleTime: 2 * 60 * 1000, // 2 minutes
  });
};
