"use client";

import { useState } from "react";
import Link from "next/link";
import { ArrowLeft, RefreshCw, CheckCircle } from "lucide-react";
import { AuthGuard } from "@/components/auth";
import { useDashboard } from "@/hooks/services";
import { stockApi } from "@/services/api";
import {
  OverviewCards,
  RecDistributionChart,
  ScoreDistributionChart,
  TickerTable,
  RegimeChart,
  TimelineTable,
} from "@/components/DashboardCharts";

export default function DashboardPage() {
  const { data: response, isLoading, isError, error, refetch, isFetching } = useDashboard();
  const [isVerifying, setIsVerifying] = useState(false);
  const [verifyResult, setVerifyResult] = useState<{
    verified_5d: number;
    verified_10d: number;
    verified_20d: number;
    total_pending: number;
    total_eligible: number;
  } | null>(null);

  const dashboard = response?.data;

  const handleVerify = async () => {
    setIsVerifying(true);
    setVerifyResult(null);
    try {
      const res = await stockApi.verifyRecommendations();
      if (res.success) {
        setVerifyResult(res.data);
        // Refresh dashboard data after verification
        refetch();
      }
    } catch {
      // Error handled silently, user can retry
    } finally {
      setIsVerifying(false);
    }
  };

  const totalVerified = verifyResult
    ? verifyResult.verified_5d + verifyResult.verified_10d + verifyResult.verified_20d
    : 0;

  return (
    <AuthGuard>
      <main className="min-h-screen bg-slate-900">
        {/* Header */}
        <header className="bg-slate-800 border-b border-slate-700 px-4 py-4">
          <div className="flex items-center justify-between max-w-7xl mx-auto">
            <div className="flex items-center gap-3">
              <Link
                href="/"
                className="p-2 rounded-lg hover:bg-slate-700 text-slate-400 hover:text-white transition-colors"
              >
                <ArrowLeft className="w-5 h-5" />
              </Link>
              <h1 className="text-xl font-bold text-white">
                Dashboard de Performance
              </h1>
            </div>
            <div className="flex items-center gap-2">
              <button
                onClick={handleVerify}
                disabled={isVerifying}
                className={`flex items-center gap-2 px-3 py-2 bg-emerald-600/20 text-emerald-400 border border-emerald-500/30 rounded-lg text-sm font-medium transition-colors ${
                  isVerifying ? "opacity-50 cursor-not-allowed" : "hover:bg-emerald-600/30"
                }`}
              >
                <CheckCircle className={`w-4 h-4 ${isVerifying ? "animate-pulse" : ""}`} />
                {isVerifying ? "Verificando..." : "Verificar Resultados"}
              </button>
              <button
                onClick={() => refetch()}
                disabled={isFetching}
                className={`p-2 bg-slate-700 text-gray-300 rounded-lg transition-colors ${
                  isFetching ? "opacity-50 cursor-not-allowed" : "hover:bg-slate-600"
                }`}
              >
                <RefreshCw className={`w-5 h-5 ${isFetching ? "animate-spin" : ""}`} />
              </button>
            </div>
          </div>
        </header>

        {/* Content */}
        <div className="max-w-7xl mx-auto p-4 space-y-6">
          {/* Verify Result Banner */}
          {verifyResult && (
            <div className={`rounded-xl p-4 border ${
              totalVerified > 0
                ? "bg-emerald-500/10 border-emerald-500/30"
                : "bg-yellow-500/10 border-yellow-500/30"
            }`}>
              {totalVerified > 0 ? (
                <p className="text-emerald-400 text-sm">
                  Verificacao concluida: {verifyResult.verified_5d} ret. 5d,{" "}
                  {verifyResult.verified_10d} ret. 10d, {verifyResult.verified_20d} ret. 20d
                  atualizados.
                </p>
              ) : (
                <p className="text-yellow-400 text-sm">
                  Nenhuma recomendacao elegivel para verificacao.{" "}
                  {verifyResult.total_pending > 0
                    ? `${verifyResult.total_pending} pendentes ainda nao atingiram 5 dias.`
                    : "Todas ja foram verificadas."}
                </p>
              )}
            </div>
          )}

          {isLoading && (
            <div className="flex items-center justify-center py-20">
              <div className="text-center">
                <RefreshCw className="w-8 h-8 text-blue-400 animate-spin mx-auto mb-3" />
                <p className="text-slate-400">Carregando dados de performance...</p>
              </div>
            </div>
          )}

          {isError && (
            <div className="bg-red-500/10 border border-red-500/30 rounded-xl p-6 text-center">
              <p className="text-red-400 font-medium">Erro ao carregar dashboard</p>
              <p className="text-red-400/70 text-sm mt-1">{error?.message}</p>
              <button
                onClick={() => refetch()}
                className="mt-3 px-4 py-2 bg-red-500/20 text-red-400 rounded-lg hover:bg-red-500/30 text-sm"
              >
                Tentar novamente
              </button>
            </div>
          )}

          {dashboard && (
            <>
              {/* Overview Cards */}
              <OverviewCards data={dashboard.overview} />

              {/* Charts Row 1: Distribution */}
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                <RecDistributionChart data={dashboard.rec_distribution} />
                <ScoreDistributionChart data={dashboard.score_distribution} />
              </div>

              {/* Charts Row 2: Ticker Tables */}
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                <TickerTable
                  title="Melhores Tickers (Ret. 5d)"
                  tickers={dashboard.best_tickers}
                  variant="best"
                />
                <TickerTable
                  title="Piores Tickers (Ret. 5d)"
                  tickers={dashboard.worst_tickers}
                  variant="worst"
                />
              </div>

              {/* Charts Row 3: Regime + All Tickers */}
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                <RegimeChart data={dashboard.regime_performance} />
                <TickerTable
                  title="Todos os Tickers"
                  tickers={dashboard.all_tickers}
                  variant="best"
                />
              </div>

              {/* Timeline */}
              <TimelineTable data={dashboard.timeline} />
            </>
          )}
        </div>
      </main>
    </AuthGuard>
  );
}
