import type { StockAnalyzed, PaginationData, TimeframeInterval } from "@/types";

export type StockAnalysisState = {
  // Stock selection
  selectedTickers: string[];

  // Filters (not persisted)
  searchTerm: string;
  sectorFilter: string;

  // Analysis results
  analyzedStocks: StockAnalyzed[];
  paginationInfo: PaginationData | null;
  currentPage: number;
  symbolsToAnalyze: string[];

  // Settings
  selectedInterval: TimeframeInterval;

  // Loading state
  isAnalyzing: boolean;

  // Metadados
  lastAnalyzedAt: string | null;

  // Hydration
  isHydrated: boolean;
};

export type StockAnalysisAction =
  | { type: "HYDRATE"; payload: Partial<StockAnalysisState> }
  | { type: "SET_HYDRATED" }
  | { type: "TOGGLE_STOCK"; payload: string }
  | { type: "SELECT_STOCKS"; payload: string[] }
  | { type: "CLEAR_SELECTION" }
  | { type: "SET_SEARCH_TERM"; payload: string }
  | { type: "SET_SECTOR_FILTER"; payload: string }
  | { type: "SET_INTERVAL"; payload: TimeframeInterval }
  | {
      type: "SET_ANALYSIS_RESULT";
      payload: { stocks: StockAnalyzed[]; pagination: PaginationData | null };
    }
  | {
      type: "APPEND_ANALYSIS_RESULT";
      payload: { stocks: StockAnalyzed[]; pagination: PaginationData | null };
    }
  | { type: "START_ANALYSIS"; payload: { symbols: string[]; page: number } }
  | { type: "CLEAR_ANALYSIS" }
  | { type: "SET_LOADING"; payload: boolean }
  | { type: "SET_CURRENT_PAGE"; payload: number };

export type StockAnalysisContextValue = {
  state: StockAnalysisState;
  dispatch: React.Dispatch<StockAnalysisAction>;
};

export type StockAnalysisProviderProps = {
  children: React.ReactNode;
};
