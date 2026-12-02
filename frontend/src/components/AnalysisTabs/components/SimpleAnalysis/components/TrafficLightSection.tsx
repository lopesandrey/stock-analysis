/**
 * TrafficLightSection - Displays the current situation with traffic light indicators
 */
import { Shield } from "lucide-react";
import {
  getTrafficLight,
  analyzeTrend,
  analyzeMomentum,
  analyzeVolume,
  analyzeVolatility,
  type AnalysisResult,
} from "../helpers/analysisHelpers";

type TrafficLightItemProps = {
  label: string;
  analysis: AnalysisResult;
};

const TrafficLightItem = ({ label, analysis }: TrafficLightItemProps) => {
  const light = getTrafficLight(analysis.status);
  return (
    <div className="flex items-center justify-between py-2 px-3 bg-slate-700/30 rounded-lg">
      <span className="text-gray-400 text-sm">{label}</span>
      <div className="flex items-center gap-2">
        <span className="text-lg">{light.emoji}</span>
        <div className="text-right">
          <span className={`font-medium ${light.color}`}>{analysis.label}</span>
          <p className="text-xs text-gray-500">{analysis.description}</p>
        </div>
      </div>
    </div>
  );
};

type TrafficLightSectionProps = {
  trend: string;
  currentPrice: number;
  sma20: number;
  sma50: number;
  rsi: number;
  volumeScore: number;
  volatilityScore: number;
};

export const TrafficLightSection = (props: TrafficLightSectionProps) => {
  const {
    trend,
    currentPrice,
    sma20,
    sma50,
    rsi,
    volumeScore,
    volatilityScore,
  } = props;

  const trendAnalysis = analyzeTrend(trend, currentPrice, sma20, sma50);
  const momentumAnalysis = analyzeMomentum(rsi);
  const volumeAnalysis = analyzeVolume(volumeScore);
  const volatilityAnalysis = analyzeVolatility(volatilityScore);

  return (
    <div className="bg-slate-800/50 rounded-lg p-4">
      <div className="flex items-center gap-3 mb-4">
        <Shield className="w-5 h-5 text-purple-400" />
        <p className="text-purple-400 font-medium">Situação Atual</p>
      </div>

      <div className="space-y-2">
        <TrafficLightItem label="Tendência" analysis={trendAnalysis} />
        <TrafficLightItem label="Momentum" analysis={momentumAnalysis} />
        <TrafficLightItem label="Volume" analysis={volumeAnalysis} />
        <TrafficLightItem label="Volatilidade" analysis={volatilityAnalysis} />
      </div>
    </div>
  );
};
