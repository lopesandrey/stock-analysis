import { useQuery } from "@tanstack/react-query";
import { stockApi } from "@/services/api/stockApi";
import type { StockBasicResponse } from "@/types";

const PAGE_SIZE = 50;

type UseGetStocksBasicOptions = {
  enabled?: boolean;
  search?: string;
  page?: number;
};

export const useGetStocksBasic = (options: UseGetStocksBasicOptions = {}) => {
  const { enabled = true, search, page = 1 } = options;

  const query = useQuery<StockBasicResponse, Error>({
    queryKey: ["stocks-basic", search || "all", page],
    queryFn: () =>
      stockApi.getStocksBasic({
        search,
        limit: PAGE_SIZE,
        offset: (page - 1) * PAGE_SIZE,
      }),
    staleTime: 1000 * 60 * 5,
    enabled,
  });

  const stocks = query.data?.data ?? [];
  const totalStocks = query.data?.totalStocks ?? 0;
  const totalPages = Math.max(1, Math.ceil(totalStocks / PAGE_SIZE));
  const timestamp = query.data?.timestamp;

  return {
    stocks,
    totalStocks,
    totalPages,
    currentPage: page,
    hasMore: query.data?.hasMore ?? false,
    timestamp,
    isLoading: query.isLoading,
    isError: query.isError,
    error: query.error,
    isFetching: query.isFetching,
    refetch: query.refetch,
  };
};
