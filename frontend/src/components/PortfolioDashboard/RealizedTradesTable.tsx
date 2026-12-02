"use client";

import { formatCurrency } from "@/utils";
import type { RealizedTrade } from "@/types";

type RealizedTradesTableProps = {
  trades: RealizedTrade[];
};

export const RealizedTradesTable = ({ trades }: RealizedTradesTableProps) => {
  if (trades.length === 0) {
    return (
      <div className="bg-slate-800 rounded-xl border border-slate-700 p-6 text-center text-slate-500">
        Nenhuma operacao realizada ainda
      </div>
    );
  }

  return (
    <div className="bg-slate-800 rounded-xl border border-slate-700 p-4">
      <h3 className="text-sm font-semibold text-white mb-3">
        Operacoes Realizadas
      </h3>
      <div className="overflow-x-auto max-h-72 overflow-y-auto">
        <table className="w-full text-sm">
          <thead className="sticky top-0 bg-slate-800">
            <tr className="border-b border-slate-700 text-slate-400 text-xs uppercase">
              <th className="text-left py-2 px-2">Ticker</th>
              <th className="text-right py-2 px-2">Qtd</th>
              <th className="text-right py-2 px-2">Compra</th>
              <th className="text-right py-2 px-2">Venda</th>
              <th className="text-right py-2 px-2">P&L</th>
              <th className="text-right py-2 px-2">Data</th>
            </tr>
          </thead>
          <tbody>
            {trades.map((trade) => {
              const positive = trade.profit_loss >= 0;
              return (
                <tr
                  key={trade.trade_id}
                  className="border-b border-slate-700/50 hover:bg-slate-700/30"
                >
                  <td className="py-2 px-2 font-medium text-white">
                    {trade.ticker}
                  </td>
                  <td className="py-2 px-2 text-right text-slate-300">
                    {trade.quantity}
                  </td>
                  <td className="py-2 px-2 text-right text-slate-300">
                    {formatCurrency(trade.avg_buy_price)}
                  </td>
                  <td className="py-2 px-2 text-right text-slate-300">
                    {formatCurrency(trade.sell_price)}
                  </td>
                  <td
                    className={`py-2 px-2 text-right font-medium ${positive ? "text-emerald-400" : "text-red-400"}`}
                  >
                    {formatCurrency(trade.profit_loss)}
                  </td>
                  <td className="py-2 px-2 text-right text-slate-400">
                    {new Date(trade.executed_at).toLocaleDateString("pt-BR")}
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
