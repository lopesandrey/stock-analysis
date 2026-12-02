import { useQuery } from "@tanstack/react-query";
import { stockApi } from "@/services/api";
import type { DashboardResponse } from "@/app/dashboard/page.types";

export const useDashboard = () => {
  return useQuery<DashboardResponse, Error>({
    queryKey: ["backtesting-dashboard"],
    queryFn: () => stockApi.getDashboard(),
    staleTime: 5 * 60 * 1000,
  });
};
