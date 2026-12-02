import type { StockIndicators } from "@/types/stock.types";

export interface IndicatorsPanelProps {
  indicators: StockIndicators;
  currentPrice: number;
}
