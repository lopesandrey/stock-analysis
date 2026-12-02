/**
 * PriceMapSection - Shows where the current price sits relative to key technical levels
 * Visual ruler layout with supports, resistances, moving averages, and Bollinger bands
 */
import { Map } from "lucide-react";
import type { StockIndicators } from "@/types";
import { formatCurrency } from "@/utils/formatters";

type PriceMapSectionProps = {
  currentPrice: number;
  indicators: StockIndicators;
};

type PriceLevel = {
  label: string;
  price: number;
  type: "support" | "resistance" | "ma" | "bb" | "current";
  color: string;
};

function buildPriceLevels(price: number, ind: StockIndicators): PriceLevel[] {
  const levels: PriceLevel[] = [
    { label: "Preco Atual", price, type: "current", color: "text-white" },
  ];

  // Moving averages
  if (ind.ema9) levels.push({ label: "EMA 9", price: ind.ema9, type: "ma", color: "text-purple-400" });
  levels.push({ label: "SMA 20", price: ind.sma20, type: "ma", color: "text-blue-400" });
  levels.push({ label: "SMA 50", price: ind.sma50, type: "ma", color: "text-cyan-400" });
  if (ind.sma200) levels.push({ label: "SMA 200", price: ind.sma200, type: "ma", color: "text-orange-400" });

  // Bollinger Bands
  levels.push({ label: "BB Superior", price: ind.bollingerUpper, type: "bb", color: "text-gray-400" });
  levels.push({ label: "BB Inferior", price: ind.bollingerLower, type: "bb", color: "text-gray-400" });

  // Supports and resistances (top 2 each)
  if (ind.supports) {
    ind.supports.slice(0, 2).forEach((s, i) => {
      levels.push({ label: `Suporte ${i + 1}`, price: s, type: "support", color: "text-emerald-400" });
    });
  }
  if (ind.resistances) {
    ind.resistances.slice(0, 2).forEach((r, i) => {
      levels.push({ label: `Resistencia ${i + 1}`, price: r, type: "resistance", color: "text-red-400" });
    });
  }

  // Sort descending by price
  return levels
    .filter(l => l.price > 0 && isFinite(l.price))
    .sort((a, b) => b.price - a.price);
}

function getDistanceLabel(price: number, currentPrice: number): string {
  const pct = ((price - currentPrice) / currentPrice) * 100;
  if (Math.abs(pct) < 0.1) return "";
  const sign = pct > 0 ? "+" : "";
  return `${sign}${pct.toFixed(1)}%`;
}

const TYPE_BG: Record<string, string> = {
  current: "bg-white/10 border border-white/30",
  support: "bg-emerald-500/5",
  resistance: "bg-red-500/5",
  ma: "bg-slate-700/30",
  bb: "bg-slate-700/20",
};

export const PriceMapSection = (props: PriceMapSectionProps) => {
  const { currentPrice, indicators } = props;
  const levels = buildPriceLevels(currentPrice, indicators);

  if (levels.length < 3) return null;

  // Find nearest support and resistance
  const nearestSupport = levels.find(l => l.type === "support" && l.price < currentPrice);
  const nearestResistance = levels.find(l => l.type === "resistance" && l.price > currentPrice);

  const supportDist = nearestSupport
    ? ((currentPrice - nearestSupport.price) / currentPrice * 100).toFixed(1)
    : null;
  const resistanceDist = nearestResistance
    ? ((nearestResistance.price - currentPrice) / currentPrice * 100).toFixed(1)
    : null;

  return (
    <div className="bg-slate-800/50 rounded-lg p-4">
      <div className="flex items-center gap-3 mb-3">
        <Map className="w-5 h-5 text-cyan-400" />
        <p className="text-cyan-400 font-medium">Mapa de Preco</p>
      </div>

      {/* Quick proximity info */}
      {(supportDist || resistanceDist) && (
        <div className="flex gap-3 mb-3">
          {nearestSupport && supportDist && (
            <div className="flex-1 bg-emerald-500/10 border border-emerald-500/20 rounded-lg px-3 py-2 text-center">
              <p className="text-gray-400 text-xs">Suporte mais proximo</p>
              <p className="text-emerald-400 font-bold text-sm">{formatCurrency(nearestSupport.price)}</p>
              <p className="text-emerald-400/70 text-xs">{supportDist}% abaixo</p>
            </div>
          )}
          {nearestResistance && resistanceDist && (
            <div className="flex-1 bg-red-500/10 border border-red-500/20 rounded-lg px-3 py-2 text-center">
              <p className="text-gray-400 text-xs">Resistencia mais proxima</p>
              <p className="text-red-400 font-bold text-sm">{formatCurrency(nearestResistance.price)}</p>
              <p className="text-red-400/70 text-xs">{resistanceDist}% acima</p>
            </div>
          )}
        </div>
      )}

      {/* Price ruler */}
      <div className="space-y-1">
        {levels.map((level, idx) => {
          const dist = getDistanceLabel(level.price, currentPrice);
          const isCurrent = level.type === "current";
          return (
            <div
              key={idx}
              className={`flex items-center gap-3 px-3 py-1.5 rounded ${TYPE_BG[level.type]} ${isCurrent ? "font-bold" : ""}`}
            >
              <span className={`text-xs w-28 ${level.color}`}>{level.label}</span>
              <div className="flex-1 border-b border-dotted border-slate-600" />
              <span className={`text-sm font-mono ${isCurrent ? "text-white" : "text-gray-300"}`}>
                {formatCurrency(level.price)}
              </span>
              {dist && (
                <span className={`text-xs w-14 text-right ${
                  dist.startsWith("+") ? "text-red-400/60" : "text-emerald-400/60"
                }`}>
                  {dist}
                </span>
              )}
              {!dist && <span className="w-14" />}
            </div>
          );
        })}
      </div>
    </div>
  );
};
