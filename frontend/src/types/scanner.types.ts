// Opportunity Scanner - Types

export type OpportunityType =
  | "WYCKOFF_SPRING"
  | "REGIME_TRANSITION"
  | "BULLISH_FVG_SUPPORT"
  | "VOLUME_BREAKOUT"
  | "INSTITUTIONAL_ACCUMULATION"
  | "BOS_CONFLUENCE"
  | "OVERSOLD_DIVERGENCE"
  | "SMART_MONEY_DIVERGENCE";

export type UrgencyLevel = "HIGH" | "MEDIUM" | "LOW";

export type SystemValidationStatus = "VALIDATED" | "WARNING" | "REJECTED" | "PENDING";

export interface Opportunity {
  id: number;
  symbol: string;
  name: string | null;
  sector: string | null;
  opportunity_type: OpportunityType;
  tier: string | null;
  price: number | null;
  score: number;
  urgency: UrgencyLevel;
  confidence: number;
  title: string | null;
  description: string | null;
  key_levels: Record<string, unknown> | null;
  signals: string[] | null;
  expires_at: string | null;
  detected_at: string;
  dismissed: number;
  clicked: number;
  effective_score: number;
  accuracy_modifier: number;
  backtesting_accuracy: number | null;
  historical_win_rate: number | null;

  // System validation
  system_validation_score: number | null;
  system_validation_status: SystemValidationStatus | null;
  system_validation_summary: string | null;
  system_validation_checks: Array<{ name: string; passed: boolean; reason: string }> | null;
}

export interface OpportunityResponse {
  success: boolean;
  data: Opportunity[];
  total: number;
}

export interface ScannerStatsResponse {
  success: boolean;
  data: {
    total_active: number;
    by_type: Record<string, number>;
    last_scan: string | null;
    type_performance: Record<
      string,
      {
        total_detected: number;
        total_clicked: number;
        total_correct: number;
        avg_return_5d: number | null;
        avg_return_10d: number | null;
      }
    >;
    scanner_running: boolean;
    scanner_last_cycle: string | null;
    scanner_next_cycle_interval: number;
    scanner_total_cycles: number;
  };
}

export interface OpportunityConfig {
  label: string;
  color: string;
  bgColor: string;
  borderColor: string;
}

export const OPPORTUNITY_CONFIG: Record<string, OpportunityConfig> = {
  WYCKOFF_SPRING: {
    label: "Teste de fundo",
    color: "text-emerald-400",
    bgColor: "bg-emerald-500/15",
    borderColor: "border-emerald-500/30",
  },
  REGIME_TRANSITION: {
    label: "Inicio de alta",
    color: "text-blue-400",
    bgColor: "bg-blue-500/15",
    borderColor: "border-blue-500/30",
  },
  BULLISH_FVG_SUPPORT: {
    label: "Zona de entrada",
    color: "text-cyan-400",
    bgColor: "bg-cyan-500/15",
    borderColor: "border-cyan-500/30",
  },
  VOLUME_BREAKOUT: {
    label: "Rompimento",
    color: "text-orange-400",
    bgColor: "bg-orange-500/15",
    borderColor: "border-orange-500/30",
  },
  INSTITUTIONAL_ACCUMULATION: {
    label: "Acumulacao institucional",
    color: "text-purple-400",
    bgColor: "bg-purple-500/15",
    borderColor: "border-purple-500/30",
  },
  BOS_CONFLUENCE: {
    label: "Sinais de alta",
    color: "text-teal-400",
    bgColor: "bg-teal-500/15",
    borderColor: "border-teal-500/30",
  },
  OVERSOLD_DIVERGENCE: {
    label: "Sobrevenda",
    color: "text-lime-400",
    bgColor: "bg-lime-500/15",
    borderColor: "border-lime-500/30",
  },
  SMART_MONEY_DIVERGENCE: {
    label: "Fluxo institucional",
    color: "text-fuchsia-400",
    bgColor: "bg-fuchsia-500/15",
    borderColor: "border-fuchsia-500/30",
  },
};
