import { Star, TrendingUp, TrendingDown, Minus } from "lucide-react";
import type { ReactNode } from "react";

/**
 * Displays rating stars (1-5)
 */
export const getStarsDisplay = (stars: number): ReactNode[] => {
  return Array.from({ length: 5 }, (_, i) => (
    <Star
      key={i}
      className={`w-3 h-3 ${
        i < stars ? "fill-yellow-400 text-yellow-400" : "text-gray-600"
      }`}
    />
  ));
};

/**
 * Returns the trend icon based on the type
 */
export const getTrendIcon = (trend: string): ReactNode => {
  const iconMap: Record<string, ReactNode> = {
    ALTA: <TrendingUp className="w-4 h-4 text-emerald-400" />,
    BAIXA: <TrendingDown className="w-4 h-4 text-red-400" />,
    LATERAL: <Minus className="w-4 h-4 text-yellow-400" />,
  };
  return iconMap[trend] || <Minus className="w-4 h-4 text-gray-400" />;
};

/**
 * Returns CSS classes for the trend badge
 */
export const getTrendBadgeClasses = (trend: string): string => {
  const colorMap: Record<string, string> = {
    ALTA: "bg-emerald-500/20 text-emerald-400 border-emerald-500/30",
    BAIXA: "bg-red-500/20 text-red-400 border-red-500/30",
    LATERAL: "bg-yellow-500/20 text-yellow-400 border-yellow-500/30",
  };
  return colorMap[trend] || "bg-gray-500/20 text-gray-400 border-gray-500/30";
};

/**
 * Returns CSS classes for the recommendation badge
 */
export const getRecommendationBadgeClasses = (
  recommendation: string,
): string => {
  const colorMap: Record<string, string> = {
    COMPRA: "bg-emerald-500/20 text-emerald-400 border-emerald-500/30",
    VENDA: "bg-red-500/20 text-red-400 border-red-500/30",
    AGUARDAR: "bg-yellow-500/20 text-yellow-400 border-yellow-500/30",
  };
  return (
    colorMap[recommendation] ||
    "bg-gray-500/20 text-gray-400 border-gray-500/30"
  );
};

/**
 * Returns CSS classes for the risk badge
 */
export const getRiskBadgeClasses = (risk: string): string => {
  const colorMap: Record<string, string> = {
    ALTO: "bg-red-500/20 text-red-400 border-red-500/30",
    MÉDIO: "bg-yellow-500/20 text-yellow-400 border-yellow-500/30",
    BAIXO: "bg-emerald-500/20 text-emerald-400 border-emerald-500/30",
  };
  return colorMap[risk] || "bg-gray-500/20 text-gray-400 border-gray-500/30";
};
