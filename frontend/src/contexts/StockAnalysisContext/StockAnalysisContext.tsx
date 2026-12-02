"use client";

import { createContext, useReducer, useEffect, useCallback } from "react";
import { DEFAULT_TIMEFRAME } from "@/types";
import type {
  StockAnalysisState,
  StockAnalysisAction,
  StockAnalysisContextValue,
  StockAnalysisProviderProps,
} from "./StockAnalysisContext.types";

const STORAGE_KEY = "b3-stock-analysis-state";

// Estado inicial
const initialState: StockAnalysisState = {
  selectedTickers: [],
  searchTerm: "",
  sectorFilter: "Todos",
  analyzedStocks: [],
  paginationInfo: null,
  currentPage: 1,
  symbolsToAnalyze: [],
  selectedInterval: DEFAULT_TIMEFRAME,
  isAnalyzing: false,
  lastAnalyzedAt: null,
  isHydrated: false,
};

// Fields to persist in localStorage
const PERSISTED_FIELDS: (keyof StockAnalysisState)[] = [
  "selectedTickers",
  "analyzedStocks",
  "paginationInfo",
  "currentPage",
  "symbolsToAnalyze",
  "selectedInterval",
  "lastAnalyzedAt",
];

// Reducer
const stockAnalysisReducer = (
  state: StockAnalysisState,
  action: StockAnalysisAction,
): StockAnalysisState => {
  switch (action.type) {
    case "HYDRATE":
      return {
        ...state,
        ...action.payload,
        isHydrated: true,
      };

    case "SET_HYDRATED":
      return {
        ...state,
        isHydrated: true,
      };

    case "TOGGLE_STOCK": {
      const ticker = action.payload;
      const isSelected = state.selectedTickers.includes(ticker);
      return {
        ...state,
        selectedTickers: isSelected
          ? state.selectedTickers.filter((t) => t !== ticker)
          : [...state.selectedTickers, ticker],
      };
    }

    case "SELECT_STOCKS":
      return {
        ...state,
        selectedTickers: action.payload,
      };

    case "CLEAR_SELECTION":
      return {
        ...state,
        selectedTickers: [],
      };

    case "SET_SEARCH_TERM":
      return {
        ...state,
        searchTerm: action.payload,
      };

    case "SET_SECTOR_FILTER":
      return {
        ...state,
        sectorFilter: action.payload,
      };

    case "SET_INTERVAL":
      return {
        ...state,
        selectedInterval: action.payload,
      };

    case "START_ANALYSIS":
      return {
        ...state,
        isAnalyzing: true,
        symbolsToAnalyze: action.payload.symbols,
        currentPage: action.payload.page,
        // Clears previous results on the first page
        ...(action.payload.page === 1
          ? { analyzedStocks: [], paginationInfo: null }
          : {}),
      };

    case "SET_ANALYSIS_RESULT":
      return {
        ...state,
        analyzedStocks: action.payload.stocks,
        paginationInfo: action.payload.pagination,
        isAnalyzing: false,
        lastAnalyzedAt: new Date().toISOString(),
      };

    case "APPEND_ANALYSIS_RESULT":
      return {
        ...state,
        analyzedStocks: [...state.analyzedStocks, ...action.payload.stocks],
        paginationInfo: action.payload.pagination,
        isAnalyzing: false,
        lastAnalyzedAt: new Date().toISOString(),
      };

    case "CLEAR_ANALYSIS":
      return {
        ...state,
        analyzedStocks: [],
        paginationInfo: null,
        symbolsToAnalyze: [],
        currentPage: 1,
        lastAnalyzedAt: null,
      };

    case "SET_LOADING":
      return {
        ...state,
        isAnalyzing: action.payload,
      };

    case "SET_CURRENT_PAGE":
      return {
        ...state,
        currentPage: action.payload,
      };

    default:
      return state;
  }
};

// Persistence functions
const saveToStorage = (state: StockAnalysisState) => {
  if (typeof window === "undefined") return;

  try {
    const stateToPersist: Partial<StockAnalysisState> = {};
    PERSISTED_FIELDS.forEach((field) => {
      (stateToPersist as Record<string, unknown>)[field] = state[field];
    });
    localStorage.setItem(STORAGE_KEY, JSON.stringify(stateToPersist));
  } catch (e) {
    console.warn("Failed to save state to localStorage:", e);
  }
};

const loadFromStorage = (): Partial<StockAnalysisState> | null => {
  if (typeof window === "undefined") return null;

  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    return saved ? JSON.parse(saved) : null;
  } catch (e) {
    console.warn("Failed to load state from localStorage:", e);
    return null;
  }
};

// Context
export const StockAnalysisContext =
  createContext<StockAnalysisContextValue | null>(null);

// Provider
export const StockAnalysisProvider = (props: StockAnalysisProviderProps) => {
  const { children } = props;

  const [state, dispatch] = useReducer(stockAnalysisReducer, initialState);

  // localStorage hydration
  useEffect(() => {
    const saved = loadFromStorage();
    if (saved) {
      dispatch({ type: "HYDRATE", payload: saved });
    } else {
      dispatch({ type: "SET_HYDRATED" });
    }
  }, []);

  // Automatic persistence when state changes
  useEffect(() => {
    if (state.isHydrated) {
      saveToStorage(state);
    }
  }, [state]);

  const value: StockAnalysisContextValue = {
    state,
    dispatch,
  };

  return (
    <StockAnalysisContext.Provider value={value}>
      {children}
    </StockAnalysisContext.Provider>
  );
};
