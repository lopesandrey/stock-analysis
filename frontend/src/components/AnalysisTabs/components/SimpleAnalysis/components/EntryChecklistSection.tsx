/**
 * EntryChecklistSection - Pre-flight checklist for trade entry
 * Shows clear go/no-go conditions based on technical data
 */
import { ClipboardCheck, Check, X, Minus } from "lucide-react";
import type { StockAnalysisSummary, StockIndicators } from "@/types";

type CheckStatus = "pass" | "fail" | "caution";

type CheckItem = {
  label: string;
  status: CheckStatus;
  detail: string;
};

type EntryChecklistSectionProps = {
  analysis: StockAnalysisSummary;
  indicators: StockIndicators;
  currentPrice: number;
};

function evaluateChecklist(
  analysis: StockAnalysisSummary,
  indicators: StockIndicators,
  currentPrice: number,
): CheckItem[] {
  const items: CheckItem[] = [];

  // 1. Trend alignment
  const aboveSma20 = currentPrice > indicators.sma20;
  const aboveSma50 = currentPrice > indicators.sma50;
  if (analysis.trend === "ALTA" && aboveSma20 && aboveSma50) {
    items.push({ label: "Tendencia favoravel", status: "pass", detail: "Alta, acima das medias 20 e 50" });
  } else if (analysis.trend === "ALTA" || (aboveSma20 && aboveSma50)) {
    items.push({ label: "Tendencia favoravel", status: "caution", detail: `${analysis.trend}, preco ${aboveSma20 ? "acima" : "abaixo"} da SMA20` });
  } else {
    items.push({ label: "Tendencia favoravel", status: "fail", detail: `${analysis.trend}, abaixo das medias` });
  }

  // 2. Momentum healthy
  const rsi = indicators.rsi;
  if (rsi >= 40 && rsi <= 65) {
    items.push({ label: "Momentum saudavel", status: "pass", detail: `RSI ${rsi.toFixed(0)} - zona ideal` });
  } else if (rsi >= 30 && rsi <= 70) {
    items.push({ label: "Momentum saudavel", status: "caution", detail: `RSI ${rsi.toFixed(0)} - ${rsi > 65 ? "sobrecomprado proximo" : "sobrevendido proximo"}` });
  } else {
    items.push({ label: "Momentum saudavel", status: "fail", detail: `RSI ${rsi.toFixed(0)} - ${rsi > 70 ? "sobrecomprado" : "sobrevendido"}` });
  }

  // 3. MACD alignment
  const macdBullish = indicators.macd > indicators.macdSignal;
  const histogramPositive = indicators.macdHistogram > 0;
  if (macdBullish && histogramPositive) {
    items.push({ label: "MACD confirmando", status: "pass", detail: "Acima da linha de sinal, histograma positivo" });
  } else if (macdBullish || histogramPositive) {
    items.push({ label: "MACD confirmando", status: "caution", detail: "Sinal parcial, aguardar confirmacao" });
  } else {
    items.push({ label: "MACD confirmando", status: "fail", detail: "Abaixo do sinal, histograma negativo" });
  }

  // 4. Volume supporting
  const volumeRatio = indicators.volumeRatio ?? 1;
  if (volumeRatio >= 1.2) {
    items.push({ label: "Volume suportando", status: "pass", detail: `${volumeRatio.toFixed(1)}x acima da media` });
  } else if (volumeRatio >= 0.8) {
    items.push({ label: "Volume suportando", status: "caution", detail: `${volumeRatio.toFixed(1)}x - volume na media` });
  } else {
    items.push({ label: "Volume suportando", status: "fail", detail: `${volumeRatio.toFixed(1)}x - volume fraco` });
  }

  // 5. Volatility controlled
  const volatility = indicators.volatility ?? 50;
  const bbPos = indicators.bbPosition;
  if (volatility < 30 && bbPos !== undefined && bbPos > 0.2 && bbPos < 0.8) {
    items.push({ label: "Volatilidade controlada", status: "pass", detail: "Baixa volatilidade, preco dentro das Bandas" });
  } else if (volatility < 50) {
    items.push({ label: "Volatilidade controlada", status: "caution", detail: "Volatilidade moderada" });
  } else {
    items.push({ label: "Volatilidade controlada", status: "fail", detail: "Alta volatilidade, risco elevado" });
  }

  // 6. Risk/Reward acceptable
  const rr = analysis.riskReward || 0;
  if (rr >= 2) {
    items.push({ label: "Risco/Retorno favoravel", status: "pass", detail: `R/R ${rr.toFixed(1)}:1 - excelente` });
  } else if (rr >= 1.5) {
    items.push({ label: "Risco/Retorno favoravel", status: "caution", detail: `R/R ${rr.toFixed(1)}:1 - aceitavel` });
  } else {
    items.push({ label: "Risco/Retorno favoravel", status: "fail", detail: `R/R ${rr.toFixed(1)}:1 - desfavoravel` });
  }

  return items;
}

const STATUS_CONFIG: Record<CheckStatus, { icon: typeof Check; color: string; bg: string }> = {
  pass: { icon: Check, color: "text-emerald-400", bg: "bg-emerald-500/10" },
  fail: { icon: X, color: "text-red-400", bg: "bg-red-500/10" },
  caution: { icon: Minus, color: "text-yellow-400", bg: "bg-yellow-500/10" },
};

export const EntryChecklistSection = (props: EntryChecklistSectionProps) => {
  const { analysis, indicators, currentPrice } = props;
  const items = evaluateChecklist(analysis, indicators, currentPrice);

  const passCount = items.filter(i => i.status === "pass").length;
  const total = items.length;
  const ratio = passCount / total;

  const overallColor = ratio >= 0.7 ? "text-emerald-400" : ratio >= 0.5 ? "text-yellow-400" : "text-red-400";
  const overallBg = ratio >= 0.7 ? "bg-emerald-500/20 border-emerald-500/30" : ratio >= 0.5 ? "bg-yellow-500/20 border-yellow-500/30" : "bg-red-500/20 border-red-500/30";
  const overallLabel = ratio >= 0.7 ? "Condicoes favoraveis" : ratio >= 0.5 ? "Condicoes parciais" : "Condicoes desfavoraveis";

  return (
    <div className="bg-slate-800/50 rounded-lg p-4">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-3">
          <ClipboardCheck className="w-5 h-5 text-amber-400" />
          <p className="text-amber-400 font-medium">Checklist de Entrada</p>
        </div>
        <div className={`px-3 py-1 rounded-full border text-xs font-bold ${overallBg} ${overallColor}`}>
          {passCount}/{total} {overallLabel}
        </div>
      </div>

      <div className="space-y-1.5">
        {items.map((item, idx) => {
          const config = STATUS_CONFIG[item.status];
          const Icon = config.icon;
          return (
            <div
              key={idx}
              className={`flex items-center gap-3 px-3 py-2 rounded-lg ${config.bg}`}
            >
              <div className={`flex-shrink-0 ${config.color}`}>
                <Icon className="w-4 h-4" />
              </div>
              <div className="flex-1 min-w-0">
                <span className={`text-sm font-medium ${config.color}`}>
                  {item.label}
                </span>
              </div>
              <span className="text-xs text-gray-400 text-right flex-shrink-0 max-w-[200px] truncate">
                {item.detail}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
};
