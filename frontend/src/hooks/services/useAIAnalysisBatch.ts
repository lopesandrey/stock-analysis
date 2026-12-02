import { useMutation } from "@tanstack/react-query";
import { stockApi } from "@/services/api/stockApi";
import type { AIAnalysisBatchResponse } from "@/types";

type UseAIAnalysisBatchOptions = {
  onSuccess?: (data: AIAnalysisBatchResponse) => void;
  onError?: (error: Error) => void;
};

export const useAIAnalysisBatch = (options: UseAIAnalysisBatchOptions = {}) => {
  const { onSuccess, onError } = options;

  return useMutation<AIAnalysisBatchResponse, Error, string[]>({
    mutationFn: (symbols: string[]) => stockApi.getAIAnalysisBatch(symbols),
    onSuccess,
    onError,
  });
};
