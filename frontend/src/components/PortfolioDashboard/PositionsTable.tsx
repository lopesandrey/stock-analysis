"use client";

import { useState } from "react";
import { formatCurrency, formatPercent } from "@/utils";
import type { PositionWithPL } from "@/types";

type PositionsTableProps = {
  positions: PositionWithPL[];
  onSell?: (ticker: string, quantity: number, price: number) => void;
  sellingTicker?: string | null;
};

export const PositionsTable = ({
  positions,
  onSell,
  sellingTicker,
}: PositionsTableProps) => {
  const [confirmTicker, setConfirmTicker] = useState<string | null>(null);

  if (positions.length === 0) {
    return (
      <div className="bg-slate-800 rounded-xl border border-slate-700 p-6 text-center text-slate-500">
        Nenhuma posicao aberta
      </div>
    );
  }

  const handleSellClick = (pos: PositionWithPL) => {
    if (confirmTicker === pos.ticker) {
      onSell?.(pos.ticker, pos.quantity, pos.currentPrice);
      setConfirmTicker(null);
    } else {
      setConfirmTicker(pos.ticker);
    }
  };

  return (
    <div className="bg-slate-800 rounded-xl border border-slate-700 p-4">
      <h3 className="text-sm font-semibold text-white mb-3">
        Posicoes Abertas
      </h3>
      <div className="overflow-x-auto max-h-72 overflow-y-auto">
        <table className="w-full text-sm">
          <thead className="sticky top-0 bg-slate-800">
            <tr className="border-b border-slate-700 text-slate-400 text-xs uppercase">
              <th className="text-left py-2 px-2">Ticker</th>
              <th className="text-right py-2 px-2">Qtd</th>
              <th className="text-right py-2 px-2">PM</th>
              <th className="text-right py-2 px-2">Atual</th>
              <th className="text-right py-2 px-2">P&L</th>
              <th className="text-right py-2 px-2">%</th>
              <th className="py-2 px-2 w-24"></th>
              {onSell && <th className="py-2 px-2 w-24"></th>}
            </tr>
          </thead>
          <tbody>
            {positions.map((pos) => {
              const positive = pos.profitLoss >= 0;
              const barWidth = Math.min(Math.abs(pos.profitLossPercent), 100);
              const isSelling = sellingTicker === pos.ticker;
              const isConfirming = confirmTicker === pos.ticker;
              return (
                <tr
                  key={pos.ticker}
                  className="border-b border-slate-700/50 hover:bg-slate-700/30"
                >
                  <td className="py-2 px-2 font-medium text-white">
                    {pos.ticker}
                  </td>
                  <td className="py-2 px-2 text-right text-slate-300">
                    {pos.quantity}
                  </td>
                  <td className="py-2 px-2 text-right text-slate-300">
                    {formatCurrency(pos.avgPrice)}
                  </td>
                  <td className="py-2 px-2 text-right text-slate-300">
                    {formatCurrency(pos.currentPrice)}
                  </td>
                  <td
                    className={`py-2 px-2 text-right font-medium ${positive ? "text-emerald-400" : "text-red-400"}`}
                  >
                    {formatCurrency(pos.profitLoss)}
                  </td>
                  <td
                    className={`py-2 px-2 text-right ${positive ? "text-emerald-400" : "text-red-400"}`}
                  >
                    {formatPercent(pos.profitLossPercent)}
                  </td>
                  <td className="py-2 px-2">
                    <div className="w-full bg-slate-700 rounded-full h-1.5">
                      <div
                        className={`h-1.5 rounded-full ${positive ? "bg-emerald-500" : "bg-red-500"}`}
                        style={{ width: `${barWidth}%` }}
                      />
                    </div>
                  </td>
                  {onSell && (
                    <td className="py-2 px-2 text-right">
                      {isConfirming && !isSelling ? (
                        <div className="flex items-center gap-1 justify-end">
                          <button
                            onClick={() => handleSellClick(pos)}
                            className="px-2 py-1 rounded text-xs font-medium bg-red-600 hover:bg-red-500 text-white transition-colors"
                          >
                            Confirmar
                          </button>
                          <button
                            onClick={() => setConfirmTicker(null)}
                            className="px-2 py-1 rounded text-xs font-medium bg-slate-600 hover:bg-slate-500 text-slate-300 transition-colors"
                          >
                            X
                          </button>
                        </div>
                      ) : (
                        <button
                          onClick={() => handleSellClick(pos)}
                          disabled={isSelling}
                          className={`px-3 py-1 rounded text-xs font-medium transition-colors ${
                            isSelling
                              ? "bg-slate-600 text-slate-400 cursor-not-allowed"
                              : "bg-red-500/20 text-red-400 hover:bg-red-500/40"
                          }`}
                        >
                          {isSelling ? "Vendendo..." : "Vender"}
                        </button>
                      )}
                    </td>
                  )}
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
};
