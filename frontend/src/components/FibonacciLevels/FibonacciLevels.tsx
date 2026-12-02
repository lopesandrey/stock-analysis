"use client";

import {
  FibonacciLevels as FibonacciLevelsType,
  FibonacciLevelsRaw,
  convertFibonacci,
} from "@/types/stock.types";
import { FibonacciLevelsProps } from "./FibonacciLevels.types";

/**
 * Normalizes fibonacci from snake_case (API) or camelCase into a consistent format
 */
const normalizeFibonacci = (
  fib: FibonacciLevelsType | FibonacciLevelsRaw,
): FibonacciLevelsType => {
  // Checks whether it is the raw format (snake_case)
  if ("swing_high" in fib) {
    return convertFibonacci(fib as FibonacciLevelsRaw);
  }
  return fib as FibonacciLevelsType;
};

const LEVEL_COLORS: Record<string, string> = {
  "0%": "text-green-400 bg-green-500/10",
  "23.6%": "text-green-300 bg-green-500/10",
  "38.2%": "text-yellow-400 bg-yellow-500/10",
  "50%": "text-yellow-300 bg-yellow-500/10",
  "61.8%": "text-orange-400 bg-orange-500/10",
  "78.6%": "text-red-400 bg-red-500/10",
  "100%": "text-red-500 bg-red-500/10",
  "127.2%": "text-purple-400 bg-purple-500/10",
  "161.8%": "text-purple-500 bg-purple-500/10",
};

type LevelInfo = {
  label: string;
  value: number;
  desc: string;
};

type LevelWithDiff = LevelInfo & {
  diff: number;
};

const buildLevels = (fibonacci: FibonacciLevelsType): LevelInfo[] => [
  { label: "0%", value: fibonacci.fib0, desc: "Topo" },
  { label: "23.6%", value: fibonacci.fib236, desc: "Retração leve" },
  { label: "38.2%", value: fibonacci.fib382, desc: "Retração moderada" },
  { label: "50%", value: fibonacci.fib500, desc: "Meio do movimento" },
  { label: "61.8%", value: fibonacci.fib618, desc: "Golden Ratio" },
  { label: "78.6%", value: fibonacci.fib786, desc: "Retração profunda" },
  { label: "100%", value: fibonacci.fib100, desc: "Fundo" },
  { label: "127.2%", value: fibonacci.fibExt1272, desc: "Extensão 1" },
  { label: "161.8%", value: fibonacci.fibExt1618, desc: "Extensão Golden" },
];

const findClosestLevel = (
  levels: LevelInfo[],
  currentPrice: number,
): LevelWithDiff => {
  const initialClosest: LevelWithDiff = { ...levels[0], diff: Infinity };

  return levels.reduce<LevelWithDiff>((closest, level) => {
    const diff = Math.abs(level.value - currentPrice);
    if (diff < closest.diff) {
      return { ...level, diff };
    }
    return closest;
  }, initialClosest);
};

export const FibonacciLevels = (props: FibonacciLevelsProps) => {
  const { fibonacci: fibonacciProp, currentPrice } = props;

  if (!fibonacciProp) {
    return null;
  }

  // Normalizes to camelCase if it comes in snake_case from the API
  const fibonacci = normalizeFibonacci(fibonacciProp);

  const levels = buildLevels(fibonacci);
  const closestLevel = findClosestLevel(levels, currentPrice);

  return (
    <div
      className="bg-slate-800 rounded-xl border border-slate-700 p-4"
      data-testid="fibonacci-levels"
    >
      <h3 className="text-lg font-semibold text-white mb-3 flex items-center gap-2">
        📐 Níveis de Fibonacci
      </h3>

      <div className="mb-4 p-3 bg-blue-500/10 border border-blue-500/30 rounded-lg">
        <div className="flex justify-between items-center">
          <span className="text-slate-400 text-sm">Swing High</span>
          <span className="text-green-400 font-mono">
            R$ {fibonacci.swingHigh.toFixed(2)}
          </span>
        </div>
        <div className="flex justify-between items-center mt-1">
          <span className="text-slate-400 text-sm">Swing Low</span>
          <span className="text-red-400 font-mono">
            R$ {fibonacci.swingLow.toFixed(2)}
          </span>
        </div>
        <div className="flex justify-between items-center mt-2 pt-2 border-t border-slate-700">
          <span className="text-slate-400 text-sm">Amplitude</span>
          <span className="text-white font-mono">
            R$ {(fibonacci.swingHigh - fibonacci.swingLow).toFixed(2)}
          </span>
        </div>
      </div>

      <div className="space-y-2">
        {levels.map((level) => {
          const isClosest = level.label === closestLevel.label;
          const colorClass = LEVEL_COLORS[level.label];
          const distFromPrice =
            ((level.value - currentPrice) / currentPrice) * 100;

          return (
            <div
              key={level.label}
              className={`flex items-center justify-between p-2 rounded ${
                isClosest ? "ring-2 ring-blue-500" : ""
              } ${colorClass}`}
            >
              <div className="flex items-center gap-3">
                <span className="font-bold w-16 text-right">{level.label}</span>
                <span className="text-slate-400 text-sm hidden sm:inline">
                  {level.desc}
                </span>
              </div>
              <div className="flex items-center gap-3">
                <span className="font-mono">R$ {level.value.toFixed(2)}</span>
                <span
                  className={`text-xs w-16 text-right ${
                    distFromPrice > 0 ? "text-green-400" : "text-red-400"
                  }`}
                >
                  {distFromPrice > 0 ? "+" : ""}
                  {distFromPrice.toFixed(1)}%
                </span>
              </div>
            </div>
          );
        })}
      </div>

      <div className="mt-4 p-3 bg-slate-700/50 rounded-lg">
        <div className="text-sm text-slate-400">
          <strong className="text-blue-400">Preço atual:</strong> R${" "}
          {currentPrice.toFixed(2)} — próximo ao nível{" "}
          <span className="text-yellow-400">{closestLevel.label}</span> (
          {closestLevel.desc})
        </div>
      </div>
    </div>
  );
};
