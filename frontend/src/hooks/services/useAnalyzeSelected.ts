import { useMutation } from "@tanstack/react-query";
import { stockApi } from "@/services/api/stockApi";
import type { AnalyzeSelectedResponse, TimeframeInterval } from "@/types";

type AnalyzeSelectedParams = {
  symbols: string[];
  page?: number;
  pageSize?: number;
  interval?: TimeframeInterval;
};

type UseAnalyzeSelectedOptions = {
  onSuccess?: (data: AnalyzeSelectedResponse) => void;
  onError?: (error: Error) => void;
};

export const useAnalyzeSelected = (options: UseAnalyzeSelectedOptions = {}) => {
  const { onSuccess, onError } = options;

  return useMutation<AnalyzeSelectedResponse, Error, AnalyzeSelectedParams>({
    mutationFn: (params: AnalyzeSelectedParams) =>
      stockApi.analyzeSelected(params),
    onSuccess,
    onError,
  });
};
