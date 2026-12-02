"use client";

import {
  PieChart,
  Pie,
  Cell,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";
import { REC_COLORS, REC_LABELS } from "@/app/dashboard/page.constants";
import type { RecDistributionChartProps } from "./DashboardCharts.types";

export const RecDistributionChart = ({ data }: RecDistributionChartProps) => {
  const chartData = Object.entries(data).map(([key, val]) => ({
    name: REC_LABELS[key] ?? key,
    value: val.count,
    avgScore: val.avg_score,
    fill: REC_COLORS[key] ?? "#64748b",
  }));

  return (
    <div className="bg-slate-800 rounded-xl border border-slate-700 p-4">
      <h3 className="text-sm font-semibold text-white mb-3">
        Distribuicao por Recomendacao
      </h3>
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
              label={({ name, value }) => `${name}: ${value}`}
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
              formatter={(value, name, props) => [
                `${value} (score medio: ${props.payload?.avgScore ?? "-"})`,
                String(name),
              ]}
            />
            <Legend
              wrapperStyle={{ color: "#94a3b8", fontSize: "12px" }}
            />
          </PieChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};
