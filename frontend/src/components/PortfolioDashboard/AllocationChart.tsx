"use client";

import {
  PieChart,
  Pie,
  Cell,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";
import { formatCurrency } from "@/utils";
import type { PositionWithPL } from "@/types";

type AllocationChartProps = {
  positions: PositionWithPL[];
};

const COLORS = [
  "#3b82f6",
  "#10b981",
  "#f59e0b",
  "#ef4444",
  "#8b5cf6",
  "#ec4899",
  "#06b6d4",
  "#f97316",
];

export const AllocationChart = ({ positions }: AllocationChartProps) => {
  if (positions.length === 0) {
    return (
      <div className="bg-slate-800 rounded-xl border border-slate-700 p-6 text-center text-slate-500">
        Sem posicoes para exibir alocacao
      </div>
    );
  }

  const totalValue = positions.reduce((sum, p) => sum + p.currentValue, 0);
  const chartData = positions.map((p, i) => ({
    name: p.ticker,
    value: p.currentValue,
    percent: totalValue > 0 ? (p.currentValue / totalValue) * 100 : 0,
    fill: COLORS[i % COLORS.length],
  }));

  return (
    <div className="bg-slate-800 rounded-xl border border-slate-700 p-4">
      <h3 className="text-sm font-semibold text-white mb-3">Alocacao</h3>
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={chartData}
              dataKey="value"
              nameKey="name"
              cx="50%"
              cy="50%"
              outerRadius={80}
              label={({ name, percent }: { name?: string; percent?: number }) =>
                `${name ?? ""}: ${(percent ?? 0).toFixed(0)}%`
              }
              labelLine={false}
            >
              {chartData.map((entry, i) => (
                <Cell key={i} fill={entry.fill} />
              ))}
            </Pie>
            <Tooltip
              contentStyle={{
                backgroundColor: "#1e293b",
                border: "1px solid #334155",
                borderRadius: "8px",
                color: "#fff",
              }}
              formatter={(value) => [formatCurrency(Number(value)), "Valor"]}
            />
            <Legend wrapperStyle={{ color: "#94a3b8", fontSize: "12px" }} />
          </PieChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};
