"use client";

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { useState, type ReactNode } from "react";
import { StockAnalysisProvider } from "@/contexts";
import { AuthProvider } from "@/contexts/auth";
import { FavoritesProvider } from "@/hooks/useFavorites";

type ProvidersProps = {
  children: ReactNode;
};

export const Providers = (props: ProvidersProps) => {
  const { children } = props;

  const [queryClient] = useState(
    () =>
      new QueryClient({
        defaultOptions: {
          queries: {
            staleTime: 60 * 1000, // 1 minuto
            refetchOnWindowFocus: false,
            retry: 2,
          },
        },
      }),
  );

  return (
    <QueryClientProvider client={queryClient}>
      {/* ⚠️ DEV ONLY - AuthProvider for dev login */}
      <AuthProvider>
        <FavoritesProvider>
          <StockAnalysisProvider>{children}</StockAnalysisProvider>
        </FavoritesProvider>
      </AuthProvider>
    </QueryClientProvider>
  );
};

export default Providers;
