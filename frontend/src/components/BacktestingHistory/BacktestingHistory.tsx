"use client";

import { History, CheckCircle, XCircle, Minus } from "lucide-react";
import { useBacktestingHistory } from "@/hooks/services/useBacktestingHistory";
import type { BacktestingRecord } from "@/hooks/services/useBacktestingHistory";
import { CollapsibleSection } from "@/components/CollapsibleSection";

type BacktestingHistoryProps = {
  ticker: string;
};

function formatDate(isoString: string): string {
  try {
    const d = new Date(isoString);
    return d.toLocaleDateString("pt-BR", { day: "2-digit", month: "2-digit", year: "2-digit" });
  } catch {
    return isoString.slice(0, 10);
  }
}

function ReturnBadge({ value }: { value: number | null }) {
  if (value === null || value === undefined) {
    return <span className="text-gray-500 text-xs">--</span>;
  }
  const color = value > 0 ? "text-emerald-400" : value < 0 ? "text-red-400" : "text-gray-400";
  return (
    <span className={`text-xs font-mono ${color}`}>
      {value > 0 ? "+" : ""}
      {value.toFixed(1)}%
    </span>
  );
}

function CorrectIcon({ wasCorrect }: { wasCorrect: number | null }) {
  if (wasCorrect === null || wasCorrect === undefined) {
    return <Minus className="w-4 h-4 text-gray-500" />;
  }
  return wasCorrect ? (
    <CheckCircle className="w-4 h-4 text-emerald-400" />
  ) : (
    <XCircle className="w-4 h-4 text-red-400" />
  );
}

function RecRow({ rec }: { rec: BacktestingRecord }) {
  const recColors: Record<string, string> = {
    COMPRA: "text-emerald-400",
    AGUARDAR: "text-yellow-400",
    EVITAR: "text-red-400",
    VENDA: "text-red-400",
  };

  return (
    <tr className="border-b border-slate-700/50 hover:bg-slate-700/30">
      <td className="py-2 pr-3 text-xs text-gray-400 whitespace-nowrap">
        {formatDate(rec.timestamp)}
      </td>
      <td className={`py-2 pr-3 text-xs font-medium ${recColors[rec.recommendation] || "text-gray-300"}`}>
        {rec.recommendation}
      </td>
      <td className="py-2 pr-3 text-xs text-gray-300 text-right font-mono">
        {rec.score}
      </td>
      <td className="py-2 pr-3 text-right">
        <ReturnBadge value={rec.return_5d} />
      </td>
      <td className="py-2 pr-3 text-right">
        <ReturnBadge value={rec.return_20d} />
      </td>
      <td className="py-2 text-center">
        <CorrectIcon wasCorrect={rec.was_correct} />
      </td>
    </tr>
  );
}

export const BacktestingHistory = ({ ticker }: BacktestingHistoryProps) => {
  const { data, isLoading, error } = useBacktestingHistory(ticker);

  const records = data?.data ?? [];

  if (isLoading) {
    return (
      <div className="bg-slate-800 rounded-xl border border-slate-700 p-4">
        <div className="flex items-center gap-2 text-gray-400 text-sm">
          <History className="w-4 h-4 animate-pulse" />
          Carregando historico...
        </div>
      </div>
    );
  }

  if (error || !records.length) {
    return null;
  }

  return (
    <CollapsibleSection
      title="Historico de Analises"
      count={records.length}
      defaultOpen={false}
    >
      <div className="overflow-x-auto">
        <table className="w-full text-left">
          <thead>
            <tr className="border-b border-slate-600">
              <th className="pb-2 text-xs font-medium text-gray-500 uppercase">Data</th>
              <th className="pb-2 text-xs font-medium text-gray-500 uppercase">Rec.</th>
              <th className="pb-2 text-xs font-medium text-gray-500 uppercase text-right">Score</th>
              <th className="pb-2 text-xs font-medium text-gray-500 uppercase text-right">Ret. 5d</th>
              <th className="pb-2 text-xs font-medium text-gray-500 uppercase text-right">Ret. 20d</th>
              <th className="pb-2 text-xs font-medium text-gray-500 uppercase text-center">OK?</th>
            </tr>
          </thead>
          <tbody>
            {records.map((rec) => (
              <RecRow key={rec.id} rec={rec} />
            ))}
          </tbody>
        </table>
      </div>
    </CollapsibleSection>
  );
};
