import Link from "next/link";
import { REC_COLORS } from "@/app/dashboard/page.constants";
import type { TickerTableProps } from "./DashboardCharts.types";

export const TickerTable = ({ title, tickers, variant }: TickerTableProps) => {
  const returnColor = (val: number | null) => {
    if (val == null) return "text-slate-500";
    return val > 0 ? "text-emerald-400" : val < 0 ? "text-red-400" : "text-slate-400";
  };

  const formatReturn = (val: number | null) => {
    if (val == null) return "-";
    return `${val > 0 ? "+" : ""}${val}%`;
  };

  return (
    <div className="bg-slate-800 rounded-xl border border-slate-700 p-4">
      <h3 className="text-sm font-semibold text-white mb-3">{title}</h3>
      <div className="overflow-x-auto overflow-y-auto max-h-[50rem]">
        <table className="w-full text-xs">
          <thead>
            <tr className="text-slate-500 border-b border-slate-700">
              <th className="text-left py-2 pr-2">Ticker</th>
              <th className="text-right py-2 px-2">Analises</th>
              <th className="text-right py-2 px-2">Score Med.</th>
              <th className="text-center py-2 px-2">Ult. Rec.</th>
              <th className="text-right py-2 px-2">Ult. Score</th>
              <th className="text-right py-2 px-2">Ret. 5d</th>
              <th className="text-right py-2 pl-2">Ret. 20d</th>
            </tr>
          </thead>
          <tbody>
            {tickers.map((t) => (
              <tr
                key={t.ticker}
                className="border-b border-slate-700/50 last:border-0 hover:bg-slate-700/30"
              >
                <td className="py-2 pr-2">
                  <Link
                    href={`/analysis/${t.ticker}`}
                    className="text-blue-400 hover:text-blue-300 font-medium"
                  >
                    {t.ticker}
                  </Link>
                </td>
                <td className="text-right py-2 px-2 text-slate-300">
                  {t.count}
                </td>
                <td className="text-right py-2 px-2 text-slate-300">
                  {t.avg_score}
                </td>
                <td className="py-2 px-2 text-center">
                  <span
                    className="px-1.5 py-0.5 rounded text-[10px] font-medium"
                    style={{
                      color: REC_COLORS[t.last_recommendation] ?? "#94a3b8",
                      backgroundColor: `${REC_COLORS[t.last_recommendation] ?? "#94a3b8"}20`,
                    }}
                  >
                    {t.last_recommendation}
                  </span>
                </td>
                <td className="text-right py-2 px-2 text-slate-300">
                  {t.last_score}
                </td>
                <td
                  className={`text-right py-2 px-2 font-medium ${returnColor(t.avg_return_5d)}`}
                >
                  {formatReturn(t.avg_return_5d)}
                </td>
                <td
                  className={`text-right py-2 pl-2 font-medium ${returnColor(t.avg_return_20d)}`}
                >
                  {formatReturn(t.avg_return_20d)}
                </td>
              </tr>
            ))}
            {tickers.length === 0 && (
              <tr>
                <td colSpan={7} className="text-center py-4 text-slate-500">
                  Sem dados avaliados ainda
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};
