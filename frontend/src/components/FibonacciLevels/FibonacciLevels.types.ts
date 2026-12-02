import { FibonacciLevels, FibonacciLevelsRaw } from "@/types/stock.types";

export type FibonacciLevelsProps = {
  fibonacci: FibonacciLevels | FibonacciLevelsRaw;
  currentPrice: number;
};
