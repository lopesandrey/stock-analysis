/**
 * Hook to fetch the fundamental analysis of a stock
 *
 * Uses stockApi.getFundamental, which already includes
 * automatic authentication interceptors.
 */

import { useState, useCallback } from "react";
import { stockApi } from "@/services/api/stockApi";
import type {
  FundamentalData,
  FundamentalAnalysisResponse,
} from "@/types/fundamental.types";

type UseFundamentalReturn = {
  data: FundamentalData | null;
  loading: boolean;
  error: string | null;
  fetchFundamental: (ticker: string) => Promise<void>;
  refetch: () => Promise<void>;
};

export const useFundamental = (
  initialTicker?: string,
): UseFundamentalReturn => {
  const [data, setData] = useState<FundamentalData | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [currentTicker, setCurrentTicker] = useState<string | null>(
    initialTicker || null,
  );

  const fetchFundamental = useCallback(async (ticker: string) => {
    if (!ticker) {
      setError("Ticker não informado");
      return;
    }

    setLoading(true);
    setError(null);
    setCurrentTicker(ticker);

    try {
      const result: FundamentalAnalysisResponse =
        await stockApi.getFundamental(ticker);

      if (!result.success) {
        throw new Error(
          result.error || "Erro ao buscar dados fundamentalistas",
        );
      }

      if (result.data) {
        setData(result.data);
      }
    } catch (err) {
      const message = err instanceof Error ? err.message : "Erro desconhecido";
      setError(message);
      setData(null);
    } finally {
      setLoading(false);
    }
  }, []);

  const refetch = useCallback(async () => {
    if (currentTicker) {
      await fetchFundamental(currentTicker);
    }
  }, [currentTicker, fetchFundamental]);

  return {
    data,
    loading,
    error,
    fetchFundamental,
    refetch,
  };
};

export default useFundamental;
