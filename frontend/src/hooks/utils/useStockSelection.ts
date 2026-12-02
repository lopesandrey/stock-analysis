import { useState, useMemo, useCallback } from "react";
import type { StockBasic } from "@/types";

type UseStockSelectionResult = {
  selectedTickers: Set<string>;
  searchTerm: string;
  sectorFilter: string;
  filteredStocks: StockBasic[];
  sectors: string[];
  setSearchTerm: (value: string) => void;
  setSectorFilter: (value: string) => void;
  toggleStock: (ticker: string) => void;
  selectAll: () => void;
  clearSelection: () => void;
  isAllSelected: boolean;
};

export const useStockSelection = (
  stocks: StockBasic[],
): UseStockSelectionResult => {
  const [selectedTickers, setSelectedTickers] = useState<Set<string>>(
    new Set(),
  );
  const [searchTerm, setSearchTerm] = useState("");
  const [sectorFilter, setSectorFilter] = useState("Todos");

  const sectors = useMemo(() => {
    const sectorSet = new Set(stocks.map((s) => s.sector));
    return ["Todos", ...Array.from(sectorSet).sort()];
  }, [stocks]);

  const filteredStocks = useMemo(() => {
    return stocks.filter((stock) => {
      const matchesSearch =
        searchTerm === "" ||
        stock.ticker.toLowerCase().includes(searchTerm.toLowerCase()) ||
        stock.name.toLowerCase().includes(searchTerm.toLowerCase());

      const matchesSector =
        sectorFilter === "Todos" || stock.sector === sectorFilter;

      return matchesSearch && matchesSector;
    });
  }, [stocks, searchTerm, sectorFilter]);

  const toggleStock = useCallback((ticker: string) => {
    setSelectedTickers((prev) => {
      const newSet = new Set(prev);
      if (newSet.has(ticker)) {
        newSet.delete(ticker);
      } else {
        newSet.add(ticker);
      }
      return newSet;
    });
  }, []);

  const selectAll = useCallback(() => {
    if (selectedTickers.size === filteredStocks.length) {
      setSelectedTickers(new Set());
    } else {
      setSelectedTickers(new Set(filteredStocks.map((s) => s.ticker)));
    }
  }, [filteredStocks, selectedTickers.size]);

  const clearSelection = useCallback(() => {
    setSelectedTickers(new Set());
  }, []);

  const isAllSelected =
    selectedTickers.size === filteredStocks.length && filteredStocks.length > 0;

  return {
    selectedTickers,
    searchTerm,
    sectorFilter,
    filteredStocks,
    sectors,
    setSearchTerm,
    setSectorFilter,
    toggleStock,
    selectAll,
    clearSelection,
    isAllSelected,
  };
};
