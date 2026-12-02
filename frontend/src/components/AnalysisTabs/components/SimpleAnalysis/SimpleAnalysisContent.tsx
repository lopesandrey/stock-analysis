/**
 * SimpleAnalysisContent - Main container component
 * Composes sub-components for an actionable, didactic analysis display
 */
import type { AIAnalysisData } from "@/app/analysis/[ticker]/page.types";
import type { StockAnalysisSummary, StockIndicators } from "@/types";
import {
  VerdictSection,
  EntryChecklistSection,
  PriceMapSection,
  TrafficLightSection,
  SignalsSection,
  PromptSection,
} from "./components";

export type SimpleAnalysisContentProps = {
  analysis: StockAnalysisSummary;
  indicators: StockIndicators;
  currentPrice: number;
  aiAnalysis: AIAnalysisData;
  showPrompt: boolean;
  copied: boolean;
  onToggleShowPrompt: () => void;
  onCopyPrompt: () => void;
};

export const SimpleAnalysisContent = (props: SimpleAnalysisContentProps) => {
  const {
    analysis,
    indicators,
    currentPrice,
    aiAnalysis,
    showPrompt,
    copied,
    onToggleShowPrompt,
    onCopyPrompt,
  } = props;

  return (
    <div className="space-y-4" data-testid="simple-analysis-content">
      <VerdictSection
        score={analysis.score}
        confidence={analysis.confidence}
        recommendation={analysis.recommendation}
        trend={analysis.trend}
        trendStrength={analysis.trendStrength}
        categoryScores={analysis.categoryScores}
      />

      <EntryChecklistSection
        analysis={analysis}
        indicators={indicators}
        currentPrice={currentPrice}
      />

      <PriceMapSection
        currentPrice={currentPrice}
        indicators={indicators}
      />

      <TrafficLightSection
        trend={analysis.trend}
        currentPrice={currentPrice}
        sma20={indicators.sma20}
        sma50={indicators.sma50}
        rsi={indicators.rsi}
        volumeScore={analysis.categoryScores?.volume ?? 50}
        volatilityScore={analysis.categoryScores?.volatility ?? 50}
      />

      <SignalsSection
        bullishSignals={analysis.signals?.bullish ?? []}
        bearishSignals={analysis.signals?.bearish ?? []}
      />

      <PromptSection
        prompt={aiAnalysis?.prompt ?? ""}
        showPrompt={showPrompt}
        copied={copied}
        onToggleShowPrompt={onToggleShowPrompt}
        onCopyPrompt={onCopyPrompt}
      />
    </div>
  );
};
