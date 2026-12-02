export type HistoricalPattern = {
  type: string;
  description: string;
  win_rate: number;
  avg_return: number;
  sample_size: number;
  strength: string;
  adjustment: number;
  trend?: string;
};

export type HistoricalPatternsData = {
  patterns: HistoricalPattern[];
  total_patterns: number;
  confidence_adjustment: number;
  has_strong_pattern: boolean;
};

export type PatternsPanelProps = {
  data: HistoricalPatternsData;
};
