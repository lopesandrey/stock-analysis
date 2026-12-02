import type { StockAnalysisSummary, ConfluenceData, SmartTradePlanContext } from "@/types/stock.types";
import type { AIAnalysisData } from "@/app/analysis/[ticker]/page.types";
import type { SignalAlignment, VerdictResult } from "./RecommendationCard.types";

const ALIGNMENT_LABELS: Record<SignalAlignment, string> = {
  ALIGNED: "Sinais alinhados",
  MOSTLY_ALIGNED: "Maioria alinhada",
  DIVERGENT: "Sinais divergentes",
  CONFLICTING: "Sinais conflitantes",
};

const TREND_PT: Record<string, string> = {
  ALTA: "alta",
  BAIXA: "baixa",
  LATERAL: "lateral",
};

const STRENGTH_PT: Record<string, string> = {
  FORTE: "forte",
  MODERADO: "moderada",
  FRACO: "fraca",
};

function getAlignment(ratio: number): SignalAlignment {
  if (ratio >= 0.85) return "ALIGNED";
  if (ratio >= 0.6) return "MOSTLY_ALIGNED";
  if (ratio >= 0.4) return "DIVERGENT";
  return "CONFLICTING";
}

function isBuyish(rec: string): boolean {
  return rec === "COMPRA";
}

function isSellish(rec: string): boolean {
  return rec === "VENDA" || rec === "EVITAR";
}

export function computeVerdict(
  analysis: StockAnalysisSummary,
  confluence?: ConfluenceData,
  smartTradePlanContext?: SmartTradePlanContext,
  aiAnalysis?: AIAnalysisData,
): VerdictResult {
  // --- AI disagreement (always computed from frontend, separate endpoint) ---
  const aiContent = aiAnalysis?.aiAnalysis;
  const aiDisagreement = aiContent?.concordancia_sistema === false;
  const aiDisagreementNote = aiDisagreement
    ? (aiContent?.justificativa_discordancia ?? undefined)
    : undefined;

  // --- If backend verdict exists, use it directly ---
  const v = analysis.verdict;
  if (v) {
    return {
      recommendation: v.recommendation,
      title: v.title,
      description: v.description,
      conviction: v.conviction,
      alignment: v.alignment as SignalAlignment,
      alignmentLabel: v.alignmentLabel,
      aiDisagreement,
      aiDisagreementNote,
    };
  }

  // --- Fallback: existing frontend logic (backward compat) ---
  const rec = analysis.recommendation;
  const { bullish, bearish } = analysis.signals;
  const totalSignals = bullish.length + bearish.length;
  const bullishRatio = totalSignals > 0 ? bullish.length / totalSignals : 0.5;

  // --- Alignment score ---
  let agreeing = 0;
  let sources = 0;

  // Confluence dimension
  if (confluence) {
    sources++;
    const dir = confluence.direction;
    if ((dir === "BULLISH" && isBuyish(rec)) || (dir === "BEARISH" && isSellish(rec))) {
      agreeing++;
    }
  }

  // Smart trade plan context dimension
  if (smartTradePlanContext) {
    sources++;
    const sev = smartTradePlanContext.severity;
    if ((sev === "POSITIVE" && isBuyish(rec)) || ((sev === "CRITICAL" || sev === "WARNING") && isSellish(rec))) {
      agreeing++;
    } else if (sev === "NEUTRAL") {
      agreeing += 0.5;
    }
  }

  // AI dimension
  if (aiContent && typeof aiContent.concordancia_sistema === "boolean") {
    sources++;
    if (aiContent.concordancia_sistema) {
      agreeing++;
    }
  }

  // Signals dimension
  if (totalSignals > 0) {
    sources++;
    if ((bullishRatio > 0.5 && isBuyish(rec)) || (bullishRatio < 0.5 && isSellish(rec))) {
      agreeing++;
    } else if (bullishRatio === 0.5) {
      agreeing += 0.5;
    }
  }

  const alignmentRatio = sources > 0 ? agreeing / sources : 1;
  const alignment = getAlignment(alignmentRatio);

  // --- Conservative adjustment ---
  let finalRec = rec;
  if (alignment === "CONFLICTING" && isBuyish(rec)) {
    finalRec = "AGUARDAR";
  }

  // --- Dynamic description ---
  const clauses: string[] = [];

  // Trend clause
  const trendWord = TREND_PT[analysis.trend] ?? analysis.trend.toLowerCase();
  const strengthWord = analysis.trendStrength
    ? (STRENGTH_PT[analysis.trendStrength.toUpperCase()] ?? analysis.trendStrength.toLowerCase())
    : "";
  clauses.push(`Tendência de ${trendWord}${strengthWord ? ` ${strengthWord}` : ""}.`);

  // Confluence clause
  if (confluence) {
    if (confluence.direction === "MIXED") {
      clauses.push("Confluência mista.");
    } else {
      const dir = confluence.direction === "BULLISH" ? "bullish" : "bearish";
      const str = STRENGTH_PT[confluence.strength] ?? confluence.strength.toLowerCase();
      clauses.push(`Confluência ${dir} ${str}.`);
    }
  }

  // Context clause
  if (smartTradePlanContext && (smartTradePlanContext.severity === "WARNING" || smartTradePlanContext.severity === "CRITICAL")) {
    clauses.push(`Contexto: ${smartTradePlanContext.label}.`);
  }

  // AI disagreement clause
  if (aiDisagreement && aiDisagreementNote) {
    clauses.push(`Visão da IA: ${aiDisagreementNote}`);
  }

  return {
    recommendation: finalRec,
    description: clauses.join(" "),
    alignment,
    alignmentLabel: ALIGNMENT_LABELS[alignment],
    aiDisagreement,
    aiDisagreementNote,
  };
}
