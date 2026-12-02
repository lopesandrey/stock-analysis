export type TrendIndicators = {
  sma9: number;
  sma21: number;
  sma50: number;
  sma200: number;
  ema9: number;
  ema21: number;
  ema50: number;
  macd: number;
  macdSignal: number;
  macdHistogram: number;
  adx: number;
  plusDi: number;
  minusDi: number;
};

export type MomentumIndicators = {
  rsi14: number;
  stochasticK: number;
  stochasticD: number;
};

export type VolumeIndicators = {
  obv: number;
  obvTrend: "UP" | "DOWN" | "NEUTRAL";
  vwap: number;
  adLine: number;
  volumeSma20: number;
  volumeRatio: number;
};

export type VolatilityIndicators = {
  bollingerUpper: number;
  bollingerMiddle: number;
  bollingerLower: number;
  bollingerWidth: number;
  atr14: number;
  keltnerUpper: number;
  keltnerLower: number;
};

export type FibonacciIndicatorLevels = {
  level0: number;
  level236: number;
  level382: number;
  level500: number;
  level618: number;
  level786: number;
  level100: number;
};

export type SupportResistanceLevels = {
  supports: number[];
  resistances: number[];
  fibonacci: FibonacciIndicatorLevels;
};

export type AllIndicators = {
  ticker: string;
  period: string;
  calculatedAt: string;
  trend: TrendIndicators;
  momentum: MomentumIndicators;
  volume: VolumeIndicators;
  volatility: VolatilityIndicators;
  levels: SupportResistanceLevels;
};
