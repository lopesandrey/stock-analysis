export type InstitutionalFlowData = {
  flow_score: number;
  flow_direction: string;
  flow_strength: string;
  volume_spikes: {
    detected: boolean;
    count: number;
    spikes: Array<{
      days_ago: number;
      volume_ratio: number;
      price_change: number;
      direction: string;
    }>;
    latest_ratio: number;
  };
  ad_analysis: {
    trend: string;
    has_divergence: boolean;
    divergence_type: string | null;
  };
  smart_money_score: {
    score: number;
    interpretation: string;
  };
  institutional_blocks: {
    detected: boolean;
    count: number;
    blocks: Array<{
      days_ago: number;
      volume_ratio: number;
      direction: string;
      price_level: number;
    }>;
  };
  summary: string;
};

export type InstitutionalFlowPanelProps = {
  data: InstitutionalFlowData;
};
