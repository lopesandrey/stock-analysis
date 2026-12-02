import { Gauge, Activity } from "lucide-react";
import { formatCurrency, formatDecimal } from "@/utils/formatters";
import type { IndicatorsPanelProps } from "./IndicatorsPanel.types";

const getRsiColor = (rsi: number) => {
  if (rsi < 30) return "text-emerald-400";
  if (rsi > 70) return "text-red-400";
  return "text-gray-300";
};

const getRsiBarColor = (rsi: number) => {
  if (rsi < 30) return "bg-emerald-500";
  if (rsi > 70) return "bg-red-500";
  return "bg-blue-500";
};

export const IndicatorsPanel = (props: IndicatorsPanelProps) => {
  const { indicators, currentPrice } = props;

  const priceVsSma20 = currentPrice > indicators.sma20;
  const priceVsSma50 = currentPrice > indicators.sma50;
  const macdPositive = indicators.macdHistogram > 0;

  return (
    <section
      className="bg-slate-800 rounded-xl border border-slate-700 p-6"
      data-testid="indicators-panel"
    >
      <h2 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
        <Gauge className="w-5 h-5 text-purple-400" />
        Indicadores
      </h2>

      <div className="space-y-4">
        {/* RSI */}
        <div>
          <div className="flex items-center justify-between text-sm mb-1">
            <span className="text-gray-400">RSI (14)</span>
            <span className={`font-semibold ${getRsiColor(indicators.rsi)}`}>
              {formatDecimal(indicators.rsi, 1)}
            </span>
          </div>
          <div className="h-2 bg-slate-700 rounded-full overflow-hidden">
            <div
              className={`h-full rounded-full ${getRsiBarColor(indicators.rsi)}`}
              style={{ width: `${indicators.rsi}%` }}
            />
          </div>
          <div className="flex justify-between text-xs text-gray-500 mt-1">
            <span>Sobrevendido</span>
            <span>Sobrecomprado</span>
          </div>
        </div>

        {/* Moving Averages */}
        <div className="grid grid-cols-2 gap-3">
          <div className="bg-slate-700/50 rounded-lg p-3">
            <p className="text-gray-400 text-xs">SMA 20</p>
            <p className="text-white font-semibold">
              {formatCurrency(indicators.sma20)}
            </p>
            <p
              className={`text-xs ${priceVsSma20 ? "text-emerald-400" : "text-red-400"}`}
            >
              {priceVsSma20 ? "Acima" : "Abaixo"}
            </p>
          </div>
          <div className="bg-slate-700/50 rounded-lg p-3">
            <p className="text-gray-400 text-xs">SMA 50</p>
            <p className="text-white font-semibold">
              {formatCurrency(indicators.sma50)}
            </p>
            <p
              className={`text-xs ${priceVsSma50 ? "text-emerald-400" : "text-red-400"}`}
            >
              {priceVsSma50 ? "Acima" : "Abaixo"}
            </p>
          </div>
        </div>

        {/* MACD */}
        <div className="bg-slate-700/50 rounded-lg p-3">
          <p className="text-gray-400 text-xs mb-2">MACD</p>
          <div className="grid grid-cols-3 gap-2 text-sm">
            <div>
              <p className="text-gray-500 text-xs">Linha</p>
              <p className="text-white font-medium">
                {formatDecimal(indicators.macd)}
              </p>
            </div>
            <div>
              <p className="text-gray-500 text-xs">Sinal</p>
              <p className="text-white font-medium">
                {formatDecimal(indicators.macdSignal)}
              </p>
            </div>
            <div>
              <p className="text-gray-500 text-xs">Histograma</p>
              <p
                className={`font-medium ${macdPositive ? "text-emerald-400" : "text-red-400"}`}
              >
                {formatDecimal(indicators.macdHistogram)}
              </p>
            </div>
          </div>
        </div>

        {/* Bollinger */}
        <div className="bg-slate-700/50 rounded-lg p-3">
          <p className="text-gray-400 text-xs mb-2">Bandas de Bollinger</p>
          <div className="space-y-1 text-sm">
            <div className="flex justify-between">
              <span className="text-gray-500">Superior</span>
              <span className="text-white">
                {formatCurrency(indicators.bollingerUpper)}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-500">Média</span>
              <span className="text-white">
                {formatCurrency(indicators.bollingerMiddle)}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-500">Inferior</span>
              <span className="text-white">
                {formatCurrency(indicators.bollingerLower)}
              </span>
            </div>
          </div>
        </div>

        {/* ATR */}
        <div className="bg-slate-700/50 rounded-lg p-3">
          <div className="flex justify-between items-center">
            <div>
              <p className="text-gray-400 text-xs">ATR (14)</p>
              <p className="text-white font-semibold">
                {formatCurrency(indicators.atr)}
              </p>
            </div>
            <Activity className="w-5 h-5 text-purple-400" />
          </div>
          <p className="text-gray-500 text-xs mt-1">
            Volatilidade média diária
          </p>
        </div>
      </div>
    </section>
  );
};
