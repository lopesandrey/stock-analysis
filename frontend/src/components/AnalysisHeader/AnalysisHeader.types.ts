import type { StockDetail } from "@/types/stock.types";
import type { TimeframeInterval } from "@/types";

export interface AnalysisHeaderProps {
  stock: StockDetail;
  interval: TimeframeInterval;
  isFetching: boolean;
  onRefresh: () => void;
}
