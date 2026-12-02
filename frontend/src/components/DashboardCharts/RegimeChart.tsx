"use client";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import { REGIME_LABELS } from "@/app/dashboard/page.constants";
import type { RegimeChartProps } from "./DashboardCharts.types";

export const RegimeChart = ({ data }: RegimeChartProps) => {
  const chartData = data.map((d) => ({
    ...d,
    label: REGIME_LABELS[d.regime] ?? d.regime,
  }));

  return (
    <div className="bg-slate-800 rounded-xl border border-slate-700 p-4 max-h-[50rem] overflow-y-auto">
      <h3 className="text-sm font-semibold text-white mb-3">
        Performance por Regime de Mercado
      </h3>
      {chartData.length > 0 ? (
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chartData} layout="vertical">
              <XAxis
                type="number"
                tick={{ fill: "#94a3b8", fontSize: 12 }}
                axisLine={{ stroke: "#334155" }}
              />
              <YAxis
                type="category"
                dataKey="label"
                tick={{ fill: "#94a3b8", fontSize: 11 }}
                axisLine={{ stroke: "#334155" }}
                width={110}
              />
              <Tooltip
                contentStyle={{
                  backgroundColor: "#1e293b",
                  border: "1px solid #334155",
                  borderRadius: "8px",
                  color: "#fff",
                }}
                formatter={(value: any, name: any) => {
                  if (name === "avg_return_5d") return [`${value}%`, "Ret. Medio 5d"];
                  return [String(value), "Analises"];
                }}
                labelFormatter={(label: any, payload: any) => {
                  if (payload && payload.length > 0) {
                    const accuracy = payload[0]?.payload?.accuracy;
                    if (accuracy != null) {
                      return `${label} (Acuracia: ${accuracy}%)`;
                    }
                  }
                  return label;
                }}
              />
              <Legend
                wrapperStyle={{ fontSize: 11, color: "#94a3b8" }}
                formatter={(value: string) =>
                  value === "count" ? "Analises" : "Ret. Medio 5d"
                }
              />
              <Bar dataKey="count" name="count" fill="#6366f1" radius={[0, 4, 4, 0]} />
              <Bar dataKey="avg_return_5d" name="avg_return_5d" fill="#22d3ee" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      ) : (
        <p className="text-xs text-slate-500 text-center py-8">
          Sem dados avaliados por regime
        </p>
      )}
    </div>
  );
};
