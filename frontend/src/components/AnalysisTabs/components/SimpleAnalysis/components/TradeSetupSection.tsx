/**
 * TradeSetupSection - Displays the trade suggestion with entry, targets, and stop loss
 */
import { Target, TrendingUp, TrendingDown } from "lucide-react";
import { formatCurrency, formatPercent } from "@/utils/formatters";
import {
  calculatePercentChange,
  getRiskRewardClassification,
} from "../helpers/analysisHelpers";

type TradeSetupSectionProps = {
  currentPrice: number;
  stopLoss: number;
  target1: number;
  target2: number;
  riskReward: number;
  timeEstimate?: string;
};

export const TradeSetupSection = (props: TradeSetupSectionProps) => {
  const { currentPrice, stopLoss, target1, target2, riskReward, timeEstimate } =
    props;

  // Don't render if no valid targets
  if (target1 <= 0 || stopLoss <= 0) {
    return null;
  }

  const stopPercent = calculatePercentChange(stopLoss, currentPrice);
  const target1Percent = calculatePercentChange(target1, currentPrice);
  const target2Percent = calculatePercentChange(target2, currentPrice);
  const rrClass = getRiskRewardClassification(riskReward);

  return (
    <div className="bg-slate-800/50 rounded-lg p-4">
      <div className="flex items-center gap-3 mb-4">
        <Target className="w-5 h-5 text-amber-400" />
        <p className="text-amber-400 font-medium">Se For Operar (Sugestão)</p>
      </div>

      {/* Linear view */}
      <div className="relative mb-4 py-4">
        <div className="flex justify-between text-xs text-gray-500 mb-2">
          <span>Stop Loss</span>
          <span>Entrada</span>
          <span>Alvo 1</span>
          {target2 > 0 && <span>Alvo 2</span>}
        </div>

        {/* Progress bar */}
        <div className="h-2 bg-slate-700 rounded-full relative">
          {/* Stop zone (red) */}
          <div
            className="absolute h-full bg-red-500/50 rounded-l-full"
            style={{ width: "20%" }}
          />
          {/* Gain zone (green) */}
          <div
            className="absolute h-full bg-emerald-500/50 rounded-r-full"
            style={{ left: "40%", width: "60%" }}
          />
          {/* Entry marker */}
          <div
            className="absolute w-3 h-3 bg-blue-500 rounded-full -top-0.5"
            style={{ left: "40%" }}
          />
        </div>

        {/* Values */}
        <div className="flex justify-between text-sm mt-2">
          <div className="text-center">
            <p className="text-red-400 font-medium">
              {formatCurrency(stopLoss)}
            </p>
            <p className="text-red-400/70 text-xs">
              {formatPercent(stopPercent)}
            </p>
          </div>
          <div className="text-center">
            <p className="text-blue-400 font-medium">
              {formatCurrency(currentPrice)}
            </p>
            <p className="text-gray-500 text-xs">Atual</p>
          </div>
          <div className="text-center">
            <p className="text-emerald-400 font-medium">
              {formatCurrency(target1)}
            </p>
            <p className="text-emerald-400/70 text-xs">
              +{formatPercent(target1Percent)}
            </p>
          </div>
          {target2 > 0 && (
            <div className="text-center">
              <p className="text-emerald-400 font-medium">
                {formatCurrency(target2)}
              </p>
              <p className="text-emerald-400/70 text-xs">
                +{formatPercent(target2Percent)}
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Risco/Retorno */}
      <div className="flex items-center justify-center gap-4 p-3 bg-slate-700/30 rounded-lg">
        <div className="flex items-center gap-2">
          <TrendingDown className="w-4 h-4 text-red-400" />
          <span className="text-sm text-gray-400">Risco:</span>
          <span className="text-red-400 font-medium">
            {formatPercent(stopPercent)}
          </span>
        </div>
        <div className="h-4 w-px bg-slate-600" />
        <div className="flex items-center gap-2">
          <TrendingUp className="w-4 h-4 text-emerald-400" />
          <span className="text-sm text-gray-400">Ganho:</span>
          <span className="text-emerald-400 font-medium">
            +{formatPercent(target1Percent)}
          </span>
        </div>
        <div className="h-4 w-px bg-slate-600" />
        <div className="flex items-center gap-2">
          <span className="text-sm text-gray-400">R/R:</span>
          <span className={`font-medium ${rrClass.color}`}>
            1:{riskReward.toFixed(1)}
          </span>
          <span className="text-xs text-gray-500">{rrClass.label}</span>
        </div>
      </div>

      {/* Tempo estimado */}
      {timeEstimate && (
        <p className="text-center text-gray-500 text-sm mt-2">
          ⏱️ Tempo estimado: {timeEstimate}
        </p>
      )}
    </div>
  );
};
