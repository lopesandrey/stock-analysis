import type {
  StockAnalyzed,
  StockIndicators,
  StockAnalysisSummary,
} from "@/types/stock.types";

export type IndicatorStatus = "bullish" | "bearish" | "neutral";

export type IndicatorItem = {
  name: string;
  value: number;
  format: (v: number) => string;
  status: IndicatorStatus;
  desc: string;
};

/**
 * Data needed to display the advanced indicators
 * Can come from StockAnalyzed (ranking page) or StockDetail (details page)
 */
export type AdvancedIndicatorsData = {
  // Identification
  price: number;

  // Momentum indicators
  rsi: number;
  mfi?: number;
  stochK?: number;
  stochD?: number;

  // Trend indicators
  macd: number;
  macdSignal: number;
  macdHistogram: number;
  adx?: number;
  plusDI?: number;
  minusDI?: number;

  // Moving Averages
  ema9?: number;
  sma20: number;
  sma50: number;
  sma200?: number;
  distSma20?: number;
  distSma200?: number;

  // Volatilidade e Volume
  atr: number;
  volatility?: number;
  bbPosition?: number;
  volumeRatio?: number;
  obvTrend?: "BULLISH" | "BEARISH" | "NEUTRAL";
};

/**
 * Props of the AdvancedIndicators component
 * Accepts full StockAnalyzed data or a StockDetail adapter
 */
export type AdvancedIndicatorsProps = {
  data: AdvancedIndicatorsData;
};

/**
 * Adapter to convert StockAnalyzed into AdvancedIndicatorsData
 */
export const fromStockAnalyzed = (
  stock: StockAnalyzed,
): AdvancedIndicatorsData => ({
  price: stock.price,
  rsi: stock.rsi,
  mfi: stock.mfi,
  stochK: stock.stochK,
  stochD: stock.stochD,
  macd: stock.macd,
  macdSignal: stock.macdSignal,
  macdHistogram: stock.macdHistogram,
  adx: stock.adx,
  plusDI: stock.plusDI,
  minusDI: stock.minusDI,
  ema9: stock.ema9,
  sma20: stock.sma20,
  sma50: stock.sma50,
  sma200: stock.sma200,
  distSma20: stock.distSma20,
  distSma200: stock.distSma200,
  atr: stock.atr,
  volatility: stock.volatility,
  bbPosition: stock.bbPosition,
  volumeRatio: stock.volumeRatio,
  obvTrend: stock.obvTrend,
});

/**
 * Adapter to convert StockDetail.indicators + price into AdvancedIndicatorsData
 */
export const fromStockDetail = (
  indicators: StockIndicators,
  price: number,
  analysis?: StockAnalysisSummary,
): AdvancedIndicatorsData => {
  const distSma20 = indicators.distSma20 ?? (indicators.sma20
    ? ((price - indicators.sma20) / indicators.sma20) * 100
    : undefined);

  const distSma200 = indicators.distSma200 ?? (indicators.sma200
    ? ((price - indicators.sma200) / indicators.sma200) * 100
    : undefined);

  return {
    price,
    rsi: indicators.rsi,
    mfi: indicators.mfi,
    stochK: indicators.stochK,
    stochD: indicators.stochD,
    macd: indicators.macd,
    macdSignal: indicators.macdSignal,
    macdHistogram: indicators.macdHistogram,
    adx: indicators.adx,
    plusDI: indicators.plusDI,
    minusDI: indicators.minusDI,
    ema9: indicators.ema9,
    sma20: indicators.sma20,
    sma50: indicators.sma50,
    sma200: indicators.sma200,
    distSma20,
    distSma200,
    atr: indicators.atr,
    volatility: indicators.volatility,
    bbPosition: indicators.bbPosition,
    volumeRatio: indicators.volumeRatio,
    obvTrend: indicators.obvTrend,
  };
};
