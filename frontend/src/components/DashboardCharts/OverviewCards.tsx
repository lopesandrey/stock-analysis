import { TrendingUp, TrendingDown, Target, BarChart3, ShieldOff, Crosshair } from "lucide-react";
import type { OverviewCardsProps } from "./DashboardCharts.types";

export const OverviewCards = ({ data }: OverviewCardsProps) => {
  const cards = [
    {
      label: "Total Recomendacoes",
      value: data.total_recommendations,
      sub: `${data.total_evaluated} avaliadas`,
      icon: BarChart3,
      color: "text-blue-400",
      bg: "bg-blue-500/10 border-blue-500/30",
    },
    {
      label: "Acuracia 5d (Compras)",
      value: data.buy_accuracy_5d != null ? `${data.buy_accuracy_5d}%` : "N/A",
      sub: `${data.total_buys} compras`,
      icon: Target,
      color: "text-emerald-400",
      bg: "bg-emerald-500/10 border-emerald-500/30",
    },
    {
      label: "Acuracia 20d (Compras)",
      value: data.buy_accuracy_20d != null ? `${data.buy_accuracy_20d}%` : "N/A",
      sub: `${data.total_buys} compras`,
      icon: Crosshair,
      color: "text-cyan-400",
      bg: "bg-cyan-500/10 border-cyan-500/30",
    },
    {
      label: "Total Evitadas",
      value: data.total_avoids,
      sub: "Recomendacoes EVITAR",
      icon: ShieldOff,
      color: "text-orange-400",
      bg: "bg-orange-500/10 border-orange-500/30",
    },
    {
      label: "Retorno Medio 5d",
      value:
        data.avg_buy_return_5d != null
          ? `${data.avg_buy_return_5d > 0 ? "+" : ""}${data.avg_buy_return_5d}%`
          : "N/A",
      sub: "Em compras avaliadas",
      icon: data.avg_buy_return_5d != null && data.avg_buy_return_5d > 0 ? TrendingUp : TrendingDown,
      color:
        data.avg_buy_return_5d != null && data.avg_buy_return_5d > 0
          ? "text-emerald-400"
          : "text-red-400",
      bg:
        data.avg_buy_return_5d != null && data.avg_buy_return_5d > 0
          ? "bg-emerald-500/10 border-emerald-500/30"
          : "bg-red-500/10 border-red-500/30",
    },
    {
      label: "Retorno Medio 20d",
      value:
        data.avg_buy_return_20d != null
          ? `${data.avg_buy_return_20d > 0 ? "+" : ""}${data.avg_buy_return_20d}%`
          : "N/A",
      sub: "Em compras avaliadas",
      icon: data.avg_buy_return_20d != null && data.avg_buy_return_20d > 0 ? TrendingUp : TrendingDown,
      color:
        data.avg_buy_return_20d != null && data.avg_buy_return_20d > 0
          ? "text-emerald-400"
          : "text-red-400",
      bg:
        data.avg_buy_return_20d != null && data.avg_buy_return_20d > 0
          ? "bg-emerald-500/10 border-emerald-500/30"
          : "bg-red-500/10 border-red-500/30",
    },
  ];

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
      {cards.map((card) => (
        <div
          key={card.label}
          className={`rounded-xl border p-4 ${card.bg}`}
        >
          <div className="flex items-center justify-between mb-2">
            <span className="text-xs text-slate-400">{card.label}</span>
            <card.icon className={`w-4 h-4 ${card.color}`} />
          </div>
          <div className={`text-2xl font-bold ${card.color}`}>
            {card.value}
          </div>
          <p className="text-xs text-slate-500 mt-1">{card.sub}</p>
        </div>
      ))}
    </div>
  );
};
