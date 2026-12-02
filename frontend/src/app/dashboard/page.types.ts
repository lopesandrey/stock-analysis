export type DashboardOverview = {
  total_recommendations: number;
  total_evaluated: number;
  total_buys: number;
  total_avoids: number;
  buy_accuracy_5d: number | null;
  buy_accuracy_20d: number | null;
  avg_buy_return_5d: number | null;
  avg_buy_return_20d: number | null;
};

export type RecDistribution = Record<
  string,
  { count: number; avg_score: number }
>;

export type ScoreDistributionItem = {
  range: string;
  count: number;
};

export type TickerPerformance = {
  ticker: string;
  count: number;
  avg_score: number;
  avg_return_5d: number | null;
  avg_return_20d: number | null;
  last_recommendation: string;
  last_score: number;
};

export type RegimePerformance = {
  regime: string;
  count: number;
  avg_return_5d: number | null;
  accuracy: number | null;
};

export type TimelineItem = {
  ticker: string;
  timestamp: string;
  score: number;
  recommendation: string;
  stars: number;
  return_5d: number | null;
  return_20d: number | null;
  was_correct: boolean | null;
};

export type DashboardData = {
  overview: DashboardOverview;
  rec_distribution: RecDistribution;
  score_distribution: ScoreDistributionItem[];
  best_tickers: TickerPerformance[];
  worst_tickers: TickerPerformance[];
  all_tickers: TickerPerformance[];
  regime_performance: RegimePerformance[];
  timeline: TimelineItem[];
};

export type DashboardResponse = {
  success: boolean;
  data?: DashboardData;
  error?: string;
};
