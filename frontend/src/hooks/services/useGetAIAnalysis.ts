import { useQuery } from "@tanstack/react-query";
import { stockApi, type AIAnalysisResponse } from "@/services/api/stockApi";

type UseGetAIAnalysisProps = {
  ticker: string;
  enabled?: boolean;
};

export const useGetAIAnalysis = (props: UseGetAIAnalysisProps) => {
  const { ticker, enabled = false } = props;

  return useQuery<AIAnalysisResponse, Error>({
    queryKey: ["ai-analysis", ticker],
    queryFn: () => stockApi.getAIAnalysis(ticker),
    enabled: enabled && !!ticker,
    staleTime: 1000 * 60 * 5, // 5 minutos
    refetchOnWindowFocus: false,
  });
};
