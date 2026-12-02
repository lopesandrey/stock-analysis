"use client";

import { useState, useEffect, useCallback } from "react";
import {
  useListPortfolios,
  useCreatePortfolio,
  useCreateTrade,
  useGetPortfolioSummary,
} from "@/hooks/services";
import { useAuth } from "@/hooks/auth";
import type { Portfolio, TradeType } from "@/types";
import {
  Wallet,
  Plus,
  TrendingUp,
  TrendingDown,
  RefreshCw,
  DollarSign,
  PieChart,
  AlertCircle,
  ChevronDown,
  X,
  BarChart3,
} from "lucide-react";

type SimulatorPanelProps = {
  ticker: string;
  currentPrice: number;
  stockName: string;
};

const formatCurrency = (value: number) =>
  new Intl.NumberFormat("pt-BR", {
    style: "currency",
    currency: "BRL",
  }).format(value);

const formatPercent = (value: number, showSign = true) => {
  const sign = showSign && value > 0 ? "+" : "";
  return `${sign}${value.toFixed(2)}%`;
};

const getStorageKey = (userId: string) => `b3_simulator_portfolio_${userId}`;

export const SimulatorPanel = (props: SimulatorPanelProps) => {
  const { ticker, currentPrice, stockName } = props;
  const { user } = useAuth();

  // State
  const [selectedPortfolioId, setSelectedPortfolioId] = useState<string | null>(
    null,
  );
  const [showCreatePortfolio, setShowCreatePortfolio] = useState(false);
  const [showTradeForm, setShowTradeForm] = useState(false);
  const [tradeType, setTradeType] = useState<TradeType>("BUY");
  const [quantity, setQuantity] = useState("");
  const [price, setPrice] = useState(currentPrice.toString());
  const [portfolioName, setPortfolioName] = useState("");
  const [initialCapital, setInitialCapital] = useState("10000");
  const [error, setError] = useState<string | null>(null);
  const [initialized, setInitialized] = useState(false);

  // Queries
  const { data: portfolios = [], isLoading: loadingPortfolios } =
    useListPortfolios();

  const { data: summary, isLoading: loadingSummary } = useGetPortfolioSummary(
    { portfolioId: selectedPortfolioId || "" },
    { enabled: Boolean(selectedPortfolioId), refetchInterval: 60000 },
  );

  // Persist selected portfolio to localStorage
  const persistSelection = useCallback(
    (id: string | null) => {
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
    if (initialized || loadingPortfolios || portfolios.length === 0) return;

    let savedId: string | null = null;
    if (user?.id) {
      savedId = localStorage.getItem(getStorageKey(user.id));
    }

    // Validate saved portfolio still exists
    if (savedId && portfolios.some((p) => p.id === savedId)) {
      setSelectedPortfolioId(savedId);
    } else {
      // Fallback: auto-select first
      setSelectedPortfolioId(portfolios[0].id);
      persistSelection(portfolios[0].id);
    }
    setInitialized(true);
  }, [portfolios, loadingPortfolios, user?.id, initialized, persistSelection]);

  const handleSelectPortfolio = (id: string | null) => {
    setSelectedPortfolioId(id);
    persistSelection(id);
  };

  // Mutations
  const createPortfolio = useCreatePortfolio({
    onSuccess: (portfolio: Portfolio) => {
      handleSelectPortfolio(portfolio.id);
      setShowCreatePortfolio(false);
      setPortfolioName("");
      setInitialCapital("10000");
    },
    onError: (err: Error) => setError(err.message),
  });

  const createTrade = useCreateTrade(
    { portfolioId: selectedPortfolioId || "" },
    {
      onSuccess: () => {
        setShowTradeForm(false);
        setQuantity("");
        setPrice(currentPrice.toString());
      },
      onError: (err: Error) => setError(err.message),
    },
  );

  // Handlers
  const handleCreatePortfolio = () => {
    if (!portfolioName.trim()) {
      setError("Nome da carteira e obrigatorio");
      return;
    }
    const capital = parseFloat(initialCapital);
    if (isNaN(capital) || capital <= 0) {
      setError("Capital inicial deve ser maior que zero");
      return;
    }
    setError(null);
    createPortfolio.mutate({
      name: portfolioName.trim(),
      initialCapital: capital,
    });
  };

  const handleTrade = () => {
    const qty = parseInt(quantity);
    const prc = parseFloat(price);

    if (isNaN(qty) || qty <= 0) {
      setError("Quantidade deve ser maior que zero");
      return;
    }
    if (isNaN(prc) || prc <= 0) {
      setError("Preco deve ser maior que zero");
      return;
    }
    setError(null);
    createTrade.mutate({
      ticker,
      tradeType,
      quantity: qty,
      price: prc,
    });
  };

  const openTradeForm = (type: TradeType) => {
    setTradeType(type);
    setPrice(currentPrice.toString());
    setShowTradeForm(true);
    setError(null);
  };

  // Find position for current ticker
  const currentPosition = summary?.positions?.find((p) => p.ticker === ticker);

  return (
    <section
      className="bg-slate-800 rounded-xl border border-slate-700 p-4 mb-6"
      data-testid="simulator-panel"
    >
      {/* Error Alert */}
      {error && (
        <div className="mb-3 p-3 bg-red-500/20 border border-red-500/30 rounded-lg flex items-center gap-2">
          <AlertCircle className="w-4 h-4 text-red-400 shrink-0" />
          <span className="text-red-300 text-sm">{error}</span>
          <button
            onClick={() => setError(null)}
            className="ml-auto text-red-400 hover:text-red-300"
            data-testid="close-error"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
      )}

      {/* Top bar: Title + Portfolio selector + Create + Buy/Sell buttons */}
      <div className="flex flex-wrap items-center gap-3">
        <h2 className="text-lg font-semibold text-white flex items-center gap-2 mr-auto">
          <Wallet className="w-5 h-5 text-purple-400" />
          Simulador de Trading
        </h2>

        {!showCreatePortfolio && (
          <>
            <div className="relative">
              <select
                value={selectedPortfolioId || ""}
                onChange={(e) => handleSelectPortfolio(e.target.value || null)}
                className="bg-slate-700 border border-slate-600 rounded-lg px-3 py-2 text-white text-sm appearance-none cursor-pointer pr-8 min-w-[200px]"
                disabled={loadingPortfolios}
                data-testid="portfolio-select"
              >
                <option value="">Selecione uma carteira</option>
                {portfolios.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.name} ({formatCurrency(p.initialCapital)})
                  </option>
                ))}
              </select>
              <ChevronDown className="absolute right-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400 pointer-events-none" />
            </div>
            <button
              onClick={() => setShowCreatePortfolio(true)}
              className="px-3 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors"
              title="Criar nova carteira"
              data-testid="create-portfolio-btn"
            >
              <Plus className="w-5 h-5" />
            </button>
          </>
        )}

        {selectedPortfolioId && !showTradeForm && !showCreatePortfolio && (
          <div className="flex gap-2">
            <button
              onClick={() => openTradeForm("BUY")}
              className="flex items-center gap-2 px-4 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700 transition-colors font-medium text-sm"
              data-testid="buy-btn"
            >
              <TrendingUp className="w-4 h-4" />
              Comprar
            </button>
            <button
              onClick={() => openTradeForm("SELL")}
              disabled={!currentPosition || currentPosition.quantity === 0}
              className="flex items-center gap-2 px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors font-medium text-sm disabled:opacity-50 disabled:cursor-not-allowed"
              data-testid="sell-btn"
            >
              <TrendingDown className="w-4 h-4" />
              Vender
            </button>
          </div>
        )}
      </div>

      {/* Create Portfolio Form - expandable */}
      {showCreatePortfolio && (
        <div
          className="mt-4 p-4 bg-slate-700/50 rounded-lg"
          data-testid="create-portfolio-form"
        >
          <h3 className="text-white font-medium mb-3">Nova Carteira</h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 items-end">
            <div>
              <label className="text-gray-400 text-sm mb-1 block">Nome</label>
              <input
                type="text"
                value={portfolioName}
                onChange={(e) => setPortfolioName(e.target.value)}
                placeholder="Ex: Swing Trade"
                className="w-full bg-slate-700 border border-slate-600 rounded-lg px-3 py-2 text-white placeholder-gray-500"
                data-testid="portfolio-name-input"
              />
            </div>
            <div>
              <label className="text-gray-400 text-sm mb-1 block">
                Capital Inicial (R$)
              </label>
              <input
                type="number"
                value={initialCapital}
                onChange={(e) => setInitialCapital(e.target.value)}
                min="0"
                step="1000"
                className="w-full bg-slate-700 border border-slate-600 rounded-lg px-3 py-2 text-white"
                data-testid="initial-capital-input"
              />
            </div>
            <div className="flex gap-2">
              <button
                onClick={handleCreatePortfolio}
                disabled={createPortfolio.isPending}
                className="flex-1 px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors disabled:opacity-50"
                data-testid="confirm-create-portfolio"
              >
                {createPortfolio.isPending ? (
                  <RefreshCw className="w-4 h-4 animate-spin mx-auto" />
                ) : (
                  "Criar"
                )}
              </button>
              <button
                onClick={() => {
                  setShowCreatePortfolio(false);
                  setError(null);
                }}
                className="px-4 py-2 bg-slate-600 text-white rounded-lg hover:bg-slate-500 transition-colors"
                data-testid="cancel-create-portfolio"
              >
                Cancelar
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Metrics row: 4 columns */}
      {selectedPortfolioId && summary && (
        <div className="mt-4 grid grid-cols-2 lg:grid-cols-4 gap-3">
          <div className="bg-slate-700/50 rounded-lg p-3">
            <div className="flex items-center gap-2 text-gray-400 text-xs mb-1">
              <DollarSign className="w-3 h-3" />
              Saldo Disponivel
            </div>
            <p className="text-white font-semibold">
              {formatCurrency(summary.summary.cashBalance)}
            </p>
          </div>
          <div className="bg-slate-700/50 rounded-lg p-3">
            <div className="flex items-center gap-2 text-gray-400 text-xs mb-1">
              <PieChart className="w-3 h-3" />
              Patrimonio Total
            </div>
            <p className="text-white font-semibold">
              {formatCurrency(summary.summary.totalEquity)}
            </p>
          </div>
          <div
            className={`rounded-lg p-3 ${
              summary.summary.totalProfitLoss >= 0
                ? "bg-emerald-500/10 border border-emerald-500/30"
                : "bg-red-500/10 border border-red-500/30"
            }`}
          >
            <div className="text-gray-400 text-xs mb-1">Lucro/Prejuizo</div>
            <p
              className={`font-bold ${
                summary.summary.totalProfitLoss >= 0
                  ? "text-emerald-400"
                  : "text-red-400"
              }`}
            >
              {formatCurrency(summary.summary.totalProfitLoss)}
            </p>
            <p
              className={`text-xs ${
                summary.summary.totalProfitLoss >= 0
                  ? "text-emerald-300"
                  : "text-red-300"
              }`}
            >
              {formatPercent(summary.summary.totalProfitLossPercent)}
            </p>
          </div>
          {currentPosition ? (
            <div className="bg-blue-500/10 border border-blue-500/30 rounded-lg p-3">
              <div className="text-blue-400 text-xs mb-1">
                Posicao em {ticker}
              </div>
              <p className="text-white font-bold">
                {currentPosition.quantity} acoes
              </p>
              <div className="flex items-center gap-2 text-xs mt-1">
                <span className="text-gray-400">
                  PM: {formatCurrency(currentPosition.avgPrice)}
                </span>
                <span
                  className={
                    currentPosition.profitLoss >= 0
                      ? "text-emerald-400"
                      : "text-red-400"
                  }
                >
                  {formatPercent(currentPosition.profitLossPercent)}
                </span>
              </div>
            </div>
          ) : (
            <div className="bg-slate-700/50 rounded-lg p-3">
              <div className="flex items-center gap-2 text-gray-400 text-xs mb-1">
                <BarChart3 className="w-3 h-3" />
                Posicao em {ticker}
              </div>
              <p className="text-gray-500 font-semibold text-sm">
                Sem posicao
              </p>
            </div>
          )}
        </div>
      )}

      {/* Trade Form - expandable */}
      {selectedPortfolioId && showTradeForm && (
        <div
          className={`mt-4 p-4 rounded-lg border ${
            tradeType === "BUY"
              ? "bg-emerald-500/10 border-emerald-500/30"
              : "bg-red-500/10 border-red-500/30"
          }`}
          data-testid="trade-form"
        >
          <h3
            className={`font-medium mb-3 ${
              tradeType === "BUY" ? "text-emerald-400" : "text-red-400"
            }`}
          >
            {tradeType === "BUY" ? "Comprar" : "Vender"} {ticker}
          </h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 items-end">
            <div>
              <label className="text-gray-400 text-sm mb-1 block">
                Quantidade
              </label>
              <input
                type="number"
                value={quantity}
                onChange={(e) => setQuantity(e.target.value)}
                min="1"
                placeholder="100"
                className="w-full bg-slate-700 border border-slate-600 rounded-lg px-3 py-2 text-white"
                data-testid="quantity-input"
              />
            </div>
            <div>
              <label className="text-gray-400 text-sm mb-1 block">
                Preco (R$)
              </label>
              <input
                type="number"
                value={price}
                onChange={(e) => setPrice(e.target.value)}
                min="0.01"
                step="0.01"
                className="w-full bg-slate-700 border border-slate-600 rounded-lg px-3 py-2 text-white"
                data-testid="price-input"
              />
            </div>
            {quantity && price && (
              <div className="bg-slate-700/50 rounded-lg p-2 flex items-center justify-center">
                <span className="text-gray-400 text-sm">Total: </span>
                <span className="text-white font-bold ml-1">
                  {formatCurrency(
                    parseInt(quantity || "0") * parseFloat(price || "0"),
                  )}
                </span>
              </div>
            )}
            <div className="flex gap-2">
              <button
                onClick={handleTrade}
                disabled={createTrade.isPending}
                className={`flex-1 px-4 py-2 rounded-lg text-white transition-colors disabled:opacity-50 ${
                  tradeType === "BUY"
                    ? "bg-emerald-600 hover:bg-emerald-700"
                    : "bg-red-600 hover:bg-red-700"
                }`}
                data-testid="confirm-trade-btn"
              >
                {createTrade.isPending ? (
                  <RefreshCw className="w-4 h-4 animate-spin mx-auto" />
                ) : (
                  `Confirmar ${tradeType === "BUY" ? "Compra" : "Venda"}`
                )}
              </button>
              <button
                onClick={() => {
                  setShowTradeForm(false);
                  setError(null);
                }}
                className="px-4 py-2 bg-slate-600 text-white rounded-lg hover:bg-slate-500 transition-colors"
                data-testid="cancel-trade-btn"
              >
                Cancelar
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Loading state */}
      {selectedPortfolioId && loadingSummary && (
        <div className="flex items-center justify-center py-4 mt-4">
          <RefreshCw className="w-6 h-6 text-purple-400 animate-spin" />
        </div>
      )}

      {/* Empty state */}
      {!selectedPortfolioId &&
        portfolios.length === 0 &&
        !loadingPortfolios && (
          <div className="text-center py-6 mt-4">
            <Wallet className="w-12 h-12 text-gray-600 mx-auto mb-3" />
            <p className="text-gray-400">Nenhuma carteira criada</p>
            <p className="text-gray-500 text-sm mt-1">
              Crie uma carteira para comecar a simular operacoes
            </p>
          </div>
        )}
    </section>
  );
};

export default SimulatorPanel;
