/**
 * Formatting utilities for monetary and percentage values
 */

export const formatCurrency = (value: number | undefined | null): string => {
  if (value === undefined || value === null || isNaN(value)) {
    return "R$ --";
  }
  return new Intl.NumberFormat("pt-BR", {
    style: "currency",
    currency: "BRL",
  }).format(value);
};

export const formatPercent = (
  value: number | undefined | null,
  showSign = true,
): string => {
  if (value === undefined || value === null || isNaN(value)) {
    return "--%";
  }
  const sign = showSign && value > 0 ? "+" : "";
  return `${sign}${value.toFixed(1)}%`;
};

export const formatNumber = (
  value: number | undefined | null,
  decimals = 2,
): string => {
  if (value === undefined || value === null || isNaN(value)) {
    return "--";
  }
  return new Intl.NumberFormat("pt-BR").format(value);
};

export const formatDecimal = (
  value: number | undefined | null,
  decimals = 2,
): string => {
  if (value === undefined || value === null || isNaN(value)) {
    return "--";
  }
  return value.toFixed(decimals);
};

export const formatVolume = (value: number | undefined | null): string => {
  if (value === undefined || value === null || isNaN(value)) {
    return "--";
  }
  if (value >= 1_000_000_000) {
    return `${(value / 1_000_000_000).toFixed(1)}B`;
  }
  if (value >= 1_000_000) {
    return `${(value / 1_000_000).toFixed(1)}M`;
  }
  if (value >= 1_000) {
    return `${(value / 1_000).toFixed(1)}K`;
  }
  return value.toFixed(0);
};
