/**
 * Types for the FundamentalIndicators component
 */

import type { FundamentalData } from "@/types/fundamental.types";

export type FundamentalIndicatorsProps = {
  data: FundamentalData;
  ticker: string;
};

export type IndicatorCardProps = {
  title: string;
  icon: React.ReactNode;
  score: number;
  children: React.ReactNode;
};

export type IndicatorRowProps = {
  label: string;
  value: string;
  tooltip: string;
  isPositive?: boolean;
  isNegative?: boolean;
  isNeutral?: boolean;
};
