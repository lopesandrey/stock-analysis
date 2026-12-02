import type { StockBasic } from "@/types";

export type SidebarStockListProps = {
  stocks: StockBasic[];
  selectedTickers: Set<string>;
  onToggleStock: (ticker: string) => void;
  currentPage: number;
  totalPages: number;
  onPageChange: (page: number) => void;
};
