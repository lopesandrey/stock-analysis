export type TimeframeDetail = {
  interval: string;
  label: string;
  available: boolean;
  selected?: boolean;
  score: number | null;
  recommendation: string | null;
  direction: string | null;
  rsi: number | null;
  trend: string | null;
  regime?: string | null;
};

export type MultiTimeframeData = {
  ticker: string;
  alignment_score: number;
  alignment_level: string;
  direction: string;
  selected_interval?: string;
  bullish_count?: number;
  bearish_count?: number;
  neutral_count?: number;
  available_count?: number;
  timeframe_details: TimeframeDetail[];
  summary: string;
};

export type MultiTimeframeResponse = {
  success: boolean;
  data?: MultiTimeframeData;
  error?: string;
};

export type MultiTimeframePanelProps = {
  data: MultiTimeframeData;
};
