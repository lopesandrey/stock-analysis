"use client";

import { formatCurrency } from "@/utils";
import type { Trade } from "@/types";

type TradeHistoryTableProps = {
  trades: Trade[];
};

export const TradeHistoryTable = ({ trades }: TradeHistoryTableProps) => {
  if (trades.length === 0) {
    return (
      <div className="bg-slate-800 rounded-xl border border-slate-700 p-6 text-center text-slate-500">
        Nenhuma operacao registrada ainda
      </div>
    );
  }

  return (
    <div className="bg-slate-800 rounded-xl border border-slate-700 p-4">
      <h3 className="text-sm font-semibold text-white mb-3">
        Historico de Trades
      </h3>
      <div className="overflow-x-auto max-h-72 overflow-y-auto">
        <table className="w-full text-sm">
          <thead className="sticky top-0 bg-slate-800">
            <tr className="border-b border-slate-700 text-slate-400 text-xs uppercase">
              <th className="text-left py-2 px-2">Data</th>
              <th className="text-left py-2 px-2">Tipo</th>
              <th className="text-left py-2 px-2">Ticker</th>
              <th className="text-right py-2 px-2">Qtd</th>
              <th className="text-right py-2 px-2">Preco</th>
              <th className="text-right py-2 px-2">Total</th>
            </tr>
          </thead>
          <tbody>
            {trades.map((trade) => {
              const isBuy = trade.tradeType === "BUY";
              return (
                <tr
                  key={trade.id}
                  className="border-b border-slate-700/50 hover:bg-slate-700/30"
                >
                  <td className="py-2 px-2 text-slate-400">
                    {new Date(trade.executedAt).toLocaleDateString("pt-BR")}
                  </td>
                  <td className="py-2 px-2">
                    <span
                      className={`px-2 py-0.5 rounded text-xs font-medium ${
                        isBuy
                          ? "bg-emerald-500/20 text-emerald-400"
                          : "bg-red-500/20 text-red-400"
                      }`}
                    >
                      {trade.tradeType}
                    </span>
                  </td>
                  <td className="py-2 px-2 font-medium text-white">
                    {trade.ticker}
                  </td>
                  <td className="py-2 px-2 text-right text-slate-300">
                    {trade.quantity}
                  </td>
                  <td className="py-2 px-2 text-right text-slate-300">
                    {formatCurrency(trade.price)}
                  </td>
                  <td className="py-2 px-2 text-right text-white">
                    {formatCurrency(trade.totalValue)}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
};
