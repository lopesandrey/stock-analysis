import type { TimeframeInterval, TimeframeOption } from "@/types";

export type AppHeaderProps = {
  stocksCount: number;
  timestamp: string | undefined;
  selectedInterval: TimeframeInterval;
  timeframeOptions: TimeframeOption[];
  onIntervalChange: (interval: TimeframeInterval) => void;
  onRefresh: () => void;
  isRefreshing?: boolean;
};
