"use client";

import { CandlestickPattern } from "@/types/stock.types";

interface CandlestickPatternsProps {
  patterns: CandlestickPattern[];
}

const PATTERN_TYPE_COLORS = {
  BULLISH: {
    bg: "bg-green-500/10",
    border: "border-green-500",
    text: "text-green-400",
    icon: "↑",
  },
  BEARISH: {
    bg: "bg-red-500/10",
    border: "border-red-500",
    text: "text-red-400",
    icon: "↓",
  },
  NEUTRAL: {
    bg: "bg-yellow-500/10",
    border: "border-yellow-500",
    text: "text-yellow-400",
    icon: "→",
  },
};

const STRENGTH_LABELS: Record<string, { label: string; stars: string }> = {
  STRONG: { label: "Forte", stars: "★★★" },
  MODERATE: { label: "Moderada", stars: "★★☆" },
  MEDIUM: { label: "Moderada", stars: "★★☆" },
  WEAK: { label: "Fraca", stars: "★☆☆" },
};

const DEFAULT_STRENGTH = { label: "Desconhecida", stars: "☆☆☆" };

export const CandlestickPatterns = (props: CandlestickPatternsProps) => {
  const { patterns } = props;

  if (!patterns || patterns.length === 0) {
    return (
      <div className="bg-gray-800 rounded-lg p-4">
        <h3 className="text-lg font-semibold text-white mb-3 flex items-center gap-2">
          🕯️ Padrões de Candlestick
        </h3>
        <p className="text-gray-400 text-sm">
          Nenhum padrão significativo detectado
        </p>
      </div>
    );
  }

  return (
    <div className="bg-gray-800 rounded-lg p-4">
      <h3 className="text-lg font-semibold text-white mb-3 flex items-center gap-2">
        🕯️ Padrões de Candlestick
        <span className="text-xs bg-blue-500/20 text-blue-400 px-2 py-1 rounded">
          {patterns.length} detectados
        </span>
      </h3>

      <div className="space-y-3">
        {patterns.map((pattern, index) => {
          const typeStyle = PATTERN_TYPE_COLORS[pattern.type];
          const strengthInfo =
            STRENGTH_LABELS[pattern.strength] ?? DEFAULT_STRENGTH;

          return (
            <div
              key={`${pattern.name}-${index}`}
              className={`${typeStyle.bg} border-l-4 ${typeStyle.border} rounded-r-lg p-3`}
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <span className={`text-xl ${typeStyle.text}`}>
                    {typeStyle.icon}
                  </span>
                  <div>
                    <h4 className={`font-semibold ${typeStyle.text}`}>
                      {pattern.name}
                    </h4>
                    <p className="text-gray-400 text-sm">
                      {pattern.description}
                    </p>
                  </div>
                </div>
                <div className="text-right">
                  <div className="text-yellow-400 text-sm">
                    {strengthInfo.stars}
                  </div>
                  <div className="text-gray-500 text-xs">
                    Conf: {pattern.reliability}%
                  </div>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
