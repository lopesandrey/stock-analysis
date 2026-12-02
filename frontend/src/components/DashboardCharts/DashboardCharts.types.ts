import type {
  DashboardData,
  ScoreDistributionItem,
  TickerPerformance,
  RegimePerformance,
  TimelineItem,
} from "@/app/dashboard/page.types";

export type OverviewCardsProps = {
  data: DashboardData["overview"];
};

export type RecDistributionChartProps = {
  data: Record<string, { count: number; avg_score: number }>;
};

export type ScoreDistributionChartProps = {
  data: ScoreDistributionItem[];
};

export type TickerTableProps = {
  title: string;
  tickers: TickerPerformance[];
  variant: "best" | "worst";
};

export type RegimeChartProps = {
  data: RegimePerformance[];
};

export type TimelineTableProps = {
  data: TimelineItem[];
};
