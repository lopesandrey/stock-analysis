import { useQuery } from "@tanstack/react-query";
import { axiosClient } from "@/services/http";

type BacktestingRecord = {
  id: number;
  ticker: string;
  timestamp: string;
  price_at_recommendation: number;
  score: number;
  recommendation: string;
  stars: number;
  return_5d: number | null;
  return_10d: number | null;
  return_20d: number | null;
  was_correct: number | null;
};

type BacktestingHistoryResponse = {
  success: boolean;
  data: BacktestingRecord[];
};

const BACKTESTING_KEYS = {
  history: (ticker?: string) => ["backtesting", "history", ticker] as const,
};

export const useBacktestingHistory = (ticker?: string, enabled = true) => {
  return useQuery<BacktestingHistoryResponse, Error>({
    queryKey: BACKTESTING_KEYS.history(ticker),
    queryFn: async () => {
      const { data } = await axiosClient.get<BacktestingHistoryResponse>(
        "/backtesting/history",
        { params: { ticker, limit: 20 } },
      );
      return data;
    },
    enabled: enabled && !!ticker,
    staleTime: 60_000,
  });
};

export type { BacktestingRecord };
