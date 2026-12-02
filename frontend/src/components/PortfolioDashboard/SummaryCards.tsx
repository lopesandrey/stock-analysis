"use client";

import { TrendingUp, TrendingDown, DollarSign, Target, Wallet } from "lucide-react";
import { formatCurrency, formatPercent } from "@/utils";
import type { PortfolioSummaryData } from "@/types";

type SummaryCardsProps = {
  summary: PortfolioSummaryData;
};

export const SummaryCards = ({ summary }: SummaryCardsProps) => {
  const plPositive = summary.totalProfitLoss >= 0;
  const PlIcon = plPositive ? TrendingUp : TrendingDown;

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      {/* Patrimonio */}
      <div className="bg-slate-800 rounded-xl border border-slate-700 p-4">
        <div className="flex items-center gap-2 mb-2">
          <DollarSign className="w-4 h-4 text-blue-400" />
          <span className="text-xs text-slate-400 uppercase tracking-wide">
            Patrimonio
          </span>
        </div>
        <p className="text-xl font-bold text-white">
          {formatCurrency(summary.totalEquity)}
        </p>
        <p className="text-xs text-slate-500 mt-1">
          Investido: {formatCurrency(summary.totalInvested)}
        </p>
      </div>

      {/* P&L Total */}
      <div className="bg-slate-800 rounded-xl border border-slate-700 p-4">
        <div className="flex items-center gap-2 mb-2">
          <PlIcon
            className={`w-4 h-4 ${plPositive ? "text-emerald-400" : "text-red-400"}`}
          />
          <span className="text-xs text-slate-400 uppercase tracking-wide">
            P&L Total
          </span>
        </div>
        <p
          className={`text-xl font-bold ${plPositive ? "text-emerald-400" : "text-red-400"}`}
        >
          {formatCurrency(summary.totalProfitLoss)}
        </p>
        <p
          className={`text-xs mt-1 ${plPositive ? "text-emerald-500" : "text-red-500"}`}
        >
          {formatPercent(summary.totalProfitLossPercent)} | Realizado:{" "}
          {formatCurrency(summary.realizedProfitLoss)}
        </p>
      </div>

      {/* Win Rate */}
      <div className="bg-slate-800 rounded-xl border border-slate-700 p-4">
        <div className="flex items-center gap-2 mb-2">
          <Target className="w-4 h-4 text-amber-400" />
          <span className="text-xs text-slate-400 uppercase tracking-wide">
            Win Rate
          </span>
        </div>
        <p className="text-xl font-bold text-white">
          {summary.winRate.toFixed(0)}%
        </p>
        <p className="text-xs text-slate-500 mt-1">
          {summary.winningTrades}W / {summary.losingTrades}L ({summary.totalTrades}{" "}
          trades)
        </p>
      </div>

      {/* Caixa */}
      <div className="bg-slate-800 rounded-xl border border-slate-700 p-4">
        <div className="flex items-center gap-2 mb-2">
          <Wallet className="w-4 h-4 text-slate-400" />
          <span className="text-xs text-slate-400 uppercase tracking-wide">
            Caixa
          </span>
        </div>
        <p className="text-xl font-bold text-white">
          {formatCurrency(summary.cashBalance)}
        </p>
        <p className="text-xs text-slate-500 mt-1">
          Taxas pagas: {formatCurrency(summary.totalFeesPaid)}
        </p>
      </div>
    </div>
  );
};
