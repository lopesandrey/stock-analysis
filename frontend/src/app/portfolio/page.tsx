"use client";

import { useState, useEffect, useCallback } from "react";
import { ArrowLeft, RefreshCw, Briefcase, Plus, Settings } from "lucide-react";
import Link from "next/link";
import { AuthGuard } from "@/components/auth";
import { useAuth } from "@/hooks/auth";
import {
  useListPortfolios,
  useGetPortfolioSummary,
  useListTrades,
  useGetRealizedTrades,
  useCreateTrade,
  useCreatePortfolio,
  useUpdatePortfolio,
  useDeletePortfolio,
} from "@/hooks/services/useSimulator";
import {
  SummaryCards,
  PositionsTable,
  AllocationChart,
  RealizedTradesTable,
  TradeHistoryTable,
  PortfolioSettingsModal,
} from "@/components/PortfolioDashboard";

const getStorageKey = (userId: string) => `b3_simulator_portfolio_${userId}`;

export default function PortfolioPage() {
  const { user } = useAuth();
  const [selectedId, setSelectedId] = useState<string>("");
  const [sellingTicker, setSellingTicker] = useState<string | null>(null);
  const [initialized, setInitialized] = useState(false);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [showEditModal, setShowEditModal] = useState(false);

  const {
    data: portfolios,
    isLoading: loadingPortfolios,
  } = useListPortfolios();

  // Persist selection to localStorage
  const persistSelection = useCallback(
    (id: string) => {
      if (!user?.id) return;
      const key = getStorageKey(user.id);
      if (id) {
        localStorage.setItem(key, id);
      } else {
        localStorage.removeItem(key);
      }
    },
    [user?.id],
  );

  // Load persisted portfolio on mount / when portfolios load
  useEffect(() => {
    if (initialized || loadingPortfolios || !portfolios || portfolios.length === 0) return;

    let savedId: string | null = null;
    if (user?.id) {
      savedId = localStorage.getItem(getStorageKey(user.id));
    }

    if (savedId && portfolios.some((p) => p.id === savedId)) {
      setSelectedId(savedId);
    } else {
      setSelectedId(portfolios[0].id);
      persistSelection(portfolios[0].id);
    }
    setInitialized(true);
  }, [portfolios, loadingPortfolios, user?.id, initialized, persistSelection]);

  const handleSelectPortfolio = (id: string) => {
    setSelectedId(id);
    persistSelection(id);
  };

  const {
    data: summaryData,
    isLoading: loadingSummary,
    refetch: refetchSummary,
  } = useGetPortfolioSummary(
    { portfolioId: selectedId },
    { enabled: Boolean(selectedId) },
  );

  const { data: trades, refetch: refetchTrades } = useListTrades(
    { portfolioId: selectedId },
    { enabled: Boolean(selectedId) },
  );

  const { data: realizedTrades, refetch: refetchRealized } =
    useGetRealizedTrades(
      { portfolioId: selectedId },
      { enabled: Boolean(selectedId) },
    );

  const sellMutation = useCreateTrade(
    { portfolioId: selectedId },
    {
      onSuccess: () => {
        setSellingTicker(null);
        refetchRealized();
      },
      onError: () => {
        setSellingTicker(null);
      },
    },
  );

  // Portfolio management mutations
  const createMutation = useCreatePortfolio({
    onSuccess: (portfolio) => {
      setShowCreateModal(false);
      handleSelectPortfolio(portfolio.id);
    },
  });

  const updateMutation = useUpdatePortfolio(
    { portfolioId: selectedId },
    {
      onSuccess: () => {
        setShowEditModal(false);
      },
    },
  );

  const addFundsMutation = useUpdatePortfolio(
    { portfolioId: selectedId },
    {
      onSuccess: () => {
        refetchSummary();
      },
    },
  );

  const deleteMutation = useDeletePortfolio({
    onSuccess: () => {
      setShowEditModal(false);
      // Select first remaining portfolio or clear
      const remaining = portfolios?.filter((p) => p.id !== selectedId);
      if (remaining && remaining.length > 0) {
        handleSelectPortfolio(remaining[0].id);
      } else {
        setSelectedId("");
        persistSelection("");
      }
    },
  });

  const handleRefresh = () => {
    refetchSummary();
    refetchTrades();
    refetchRealized();
  };

  const handleSell = (ticker: string, quantity: number, price: number) => {
    setSellingTicker(ticker);
    sellMutation.mutate({
      ticker,
      tradeType: "SELL",
      quantity,
      price,
      validateFunds: false,
    });
  };

  const selectedPortfolio = portfolios?.find((p) => p.id === selectedId);
  const summary = summaryData?.summary;
  const positions = summaryData?.positions ?? [];

  return (
    <AuthGuard>
      <main className="min-h-screen bg-slate-900">
        {/* Header */}
        <header className="bg-slate-800 border-b border-slate-700">
          <div className="px-4 py-4 flex items-center justify-between">
            <div className="flex items-center gap-3">
              <Link
                href="/"
                className="p-2 rounded-lg hover:bg-slate-700 text-slate-400 hover:text-white transition-colors"
              >
                <ArrowLeft className="w-5 h-5" />
              </Link>
              <Briefcase className="w-5 h-5 text-blue-400" />
              <h1 className="text-lg font-bold text-white">Meu Portfolio</h1>
            </div>
            <div className="flex items-center gap-3">
              {portfolios && portfolios.length > 0 && (
                <select
                  value={selectedId}
                  onChange={(e) => handleSelectPortfolio(e.target.value)}
                  className="px-3 py-2 bg-slate-700 border border-slate-600 rounded-lg text-white text-sm focus:outline-none focus:border-blue-500"
                >
                  {portfolios.map((p) => (
                    <option key={p.id} value={p.id}>
                      {p.name}
                    </option>
                  ))}
                </select>
              )}
              {selectedPortfolio && (
                <button
                  onClick={() => setShowEditModal(true)}
                  className="p-2 bg-slate-700 text-slate-300 rounded-lg hover:bg-slate-600 transition-colors"
                  title="Configuracoes da carteira"
                >
                  <Settings className="w-5 h-5" />
                </button>
              )}
              <button
                onClick={() => setShowCreateModal(true)}
                className="p-2 bg-slate-700 text-slate-300 rounded-lg hover:bg-slate-600 transition-colors"
                title="Criar nova carteira"
              >
                <Plus className="w-5 h-5" />
              </button>
              <button
                onClick={handleRefresh}
                className="p-2 bg-slate-700 text-slate-300 rounded-lg hover:bg-slate-600 transition-colors"
              >
                <RefreshCw className="w-5 h-5" />
              </button>
            </div>
          </div>
        </header>

        {/* Content */}
        <div className="max-w-7xl mx-auto p-4 space-y-6">
          {/* Loading */}
          {loadingPortfolios && (
            <div className="flex items-center justify-center py-20">
              <RefreshCw className="w-6 h-6 text-blue-400 animate-spin" />
              <span className="ml-2 text-slate-400">Carregando...</span>
            </div>
          )}

          {/* No portfolios */}
          {!loadingPortfolios && (!portfolios || portfolios.length === 0) && (
            <div className="text-center py-20">
              <Briefcase className="w-12 h-12 text-slate-600 mx-auto mb-4" />
              <p className="text-slate-400 text-lg">
                Nenhuma carteira encontrada
              </p>
              <button
                onClick={() => setShowCreateModal(true)}
                className="inline-block mt-4 px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-lg transition-colors text-sm"
              >
                Criar primeira carteira
              </button>
            </div>
          )}

          {/* Loading summary */}
          {selectedId && loadingSummary && (
            <div className="flex items-center justify-center py-12">
              <RefreshCw className="w-5 h-5 text-blue-400 animate-spin" />
              <span className="ml-2 text-slate-400">
                Carregando portfolio...
              </span>
            </div>
          )}

          {/* Dashboard content */}
          {summary && (
            <>
              {/* [1] Summary Cards */}
              <SummaryCards summary={summary} />

              {/* [2] Positions + [3] Allocation */}
              <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
                <div className="lg:col-span-3">
                  <PositionsTable
                    positions={positions}
                    onSell={handleSell}
                    sellingTicker={sellingTicker}
                  />
                </div>
                <div className="lg:col-span-2">
                  <AllocationChart positions={positions} />
                </div>
              </div>

              {/* [4] Realized Trades */}
              <RealizedTradesTable trades={realizedTrades ?? []} />

              {/* [5] Trade History */}
              <TradeHistoryTable trades={trades ?? []} />
            </>
          )}
        </div>

        {/* Create Modal */}
        {showCreateModal && (
          <PortfolioSettingsModal
            mode="create"
            onClose={() => setShowCreateModal(false)}
            onCreate={(data) => createMutation.mutate(data)}
            isCreating={createMutation.isPending}
          />
        )}

        {/* Edit Modal */}
        {showEditModal && selectedPortfolio && (
          <PortfolioSettingsModal
            mode="edit"
            portfolio={selectedPortfolio}
            onClose={() => setShowEditModal(false)}
            onUpdate={(data) => updateMutation.mutate(data)}
            isUpdating={updateMutation.isPending}
            onDelete={() => deleteMutation.mutate(selectedId)}
            isDeleting={deleteMutation.isPending}
            onAddFunds={(amount) =>
              addFundsMutation.mutate({
                initialCapital: selectedPortfolio.initialCapital + amount,
              })
            }
            isAddingFunds={addFundsMutation.isPending}
          />
        )}
      </main>
    </AuthGuard>
  );
}
