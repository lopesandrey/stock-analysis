import Link from "next/link";
import { REC_COLORS } from "@/app/dashboard/page.constants";
import type { TimelineTableProps } from "./DashboardCharts.types";

export const TimelineTable = ({ data }: TimelineTableProps) => {
  const returnColor = (val: number | null) => {
    if (val == null) return "text-slate-500";
    return val > 0 ? "text-emerald-400" : val < 0 ? "text-red-400" : "text-slate-400";
  };

  const formatReturn = (val: number | null) => {
    if (val == null) return "-";
    return `${val > 0 ? "+" : ""}${val}%`;
  };

  const formatDate = (ts: string) => {
    try {
      return new Date(ts).toLocaleDateString("pt-BR", {
        day: "2-digit",
        month: "2-digit",
        hour: "2-digit",
        minute: "2-digit",
      });
    } catch {
      return ts;
    }
  };

  return (
    <div className="bg-slate-800 rounded-xl border border-slate-700 p-4">
      <h3 className="text-sm font-semibold text-white mb-3">
        Historico de Recomendacoes
      </h3>
      <div className="overflow-x-auto max-h-96 overflow-y-auto">
        <table className="w-full text-xs">
          <thead className="sticky top-0 bg-slate-800">
            <tr className="text-slate-500 border-b border-slate-700">
              <th className="text-left py-2 pr-2">Data</th>
              <th className="text-left py-2 px-2">Ticker</th>
              <th className="text-center py-2 px-2">Rec.</th>
              <th className="text-right py-2 px-2">Score</th>
              <th className="text-center py-2 px-2">Stars</th>
              <th className="text-right py-2 px-2">Ret. 5d</th>
              <th className="text-right py-2 px-2">Ret. 20d</th>
              <th className="text-center py-2 pl-2">Acertou?</th>
            </tr>
          </thead>
          <tbody>
            {data.map((item, i) => (
              <tr
                key={`${item.ticker}-${item.timestamp}-${i}`}
                className="border-b border-slate-700/50 last:border-0 hover:bg-slate-700/30"
              >
                <td className="py-1.5 pr-2 text-slate-400">
                  {formatDate(item.timestamp)}
                </td>
                <td className="py-1.5 px-2">
                  <Link
                    href={`/analysis/${item.ticker}`}
                    className="text-blue-400 hover:text-blue-300 font-medium"
                  >
                    {item.ticker}
                  </Link>
                </td>
                <td className="py-1.5 px-2 text-center">
                  <span
                    className="px-1.5 py-0.5 rounded text-[10px] font-medium"
                    style={{
                      color: REC_COLORS[item.recommendation] ?? "#94a3b8",
                      backgroundColor: `${REC_COLORS[item.recommendation] ?? "#94a3b8"}20`,
                    }}
                  >
                    {item.recommendation}
                  </span>
                </td>
                <td className="py-1.5 px-2 text-right text-slate-300">
                  {item.score}
                </td>
                <td className="py-1.5 px-2 text-center text-yellow-400 text-[10px]">
                  {"⭐".repeat(item.stars)}
                </td>
                <td
                  className={`py-1.5 px-2 text-right font-medium ${returnColor(item.return_5d)}`}
                >
                  {formatReturn(item.return_5d)}
                </td>
                <td
                  className={`py-1.5 px-2 text-right font-medium ${returnColor(item.return_20d)}`}
                >
                  {formatReturn(item.return_20d)}
                </td>
                <td className="py-1.5 pl-2 text-center">
                  {item.was_correct === true && (
                    <span className="text-emerald-400">&#10003;</span>
                  )}
                  {item.was_correct === false && (
                    <span className="text-red-400">&#10007;</span>
                  )}
                  {item.was_correct == null && (
                    <span className="text-slate-600">-</span>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
