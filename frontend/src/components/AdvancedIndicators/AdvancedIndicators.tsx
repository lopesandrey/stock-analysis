"use client";

import { Info } from "lucide-react";
import type {
  AdvancedIndicatorsProps,
  AdvancedIndicatorsData,
  IndicatorStatus,
  IndicatorItem,
} from "./AdvancedIndicators.types";

const getIndicatorStatus = (
  value: number,
  bullishThreshold: number,
  bearishThreshold: number,
  inverted = false,
): IndicatorStatus => {
  if (inverted) {
    if (value < bullishThreshold) return "bullish";
    if (value > bearishThreshold) return "bearish";
    return "neutral";
  }
  if (value > bullishThreshold) return "bullish";
  if (value < bearishThreshold) return "bearish";
  return "neutral";
};

const STATUS_COLORS: Record<IndicatorStatus, string> = {
  bullish: "text-green-400",
  bearish: "text-red-400",
  neutral: "text-yellow-400",
};

const STATUS_BG: Record<IndicatorStatus, string> = {
  bullish: "bg-green-500/10 border-green-500/30",
  bearish: "bg-red-500/10 border-red-500/30",
  neutral: "bg-yellow-500/10 border-yellow-500/30",
};

const STATUS_LABELS: Record<IndicatorStatus, string> = {
  bullish: "Favorável",
  bearish: "Desfavorável",
  neutral: "Neutro",
};

const STATUS_ICONS: Record<IndicatorStatus, string> = {
  bullish: "🟢",
  bearish: "🔴",
  neutral: "🟡",
};

// Educational explanations for each indicator
const INDICATOR_HELP: Record<string, string> = {
  "RSI (14)":
    "Mede se a ação está cara (acima de 70) ou barata (abaixo de 30). Ideal: entre 30 e 70.",
  MFI: "Similar ao RSI, mas considera o volume. Acima de 80 = muito comprada, abaixo de 20 = muito vendida.",
  "Estocástico %K":
    "Mostra a posição do preço em relação aos últimos períodos. Extremos indicam reversão.",
  "Estocástico %D":
    "Média do Estocástico. Quando %K cruza %D para cima = compra, para baixo = venda.",
  MACD: "Mostra a força da tendência. Positivo = alta, negativo = baixa.",
  "MACD Signal":
    "Linha de sinal do MACD. Cruzamentos indicam mudança de tendência.",
  "MACD Histograma":
    "Diferença entre MACD e Signal. Barras crescentes = força aumentando.",
  ADX: "Mede a FORÇA da tendência (não a direção). Acima de 25 = tendência forte.",
  "+DI / -DI":
    "Compara força de compradores (+DI) vs vendedores (-DI). Maior valor domina.",
  "EMA 9": "Média rápida. Preço acima = tendência de curto prazo positiva.",
  "SMA 20":
    "Média de 20 períodos. Referência para suporte/resistência de curto prazo.",
  "SMA 50":
    "Média de 50 períodos. Golden Cross = SMA20 > SMA50 (sinal de alta).",
  "SMA 200":
    "Média de longo prazo. Preço acima = tendência de alta de longo prazo.",
  ATR: "Volatilidade média. Valor alto = movimentos bruscos, valor baixo = estabilidade.",
  "Bollinger Band":
    "Posição nas Bandas. Acima de 100% = rompimento para cima, abaixo de 0% = para baixo.",
  "Volume Ratio":
    "Compara volume atual com média. Acima de 1.5x = interesse alto.",
  "OBV Trend":
    "Tendência de volume. BULLISH = acumulação (compradores), BEARISH = distribuição (vendedores).",
};

const buildMomentumIndicators = (
  data: AdvancedIndicatorsData,
): IndicatorItem[] => {
  const indicators: IndicatorItem[] = [
    {
      name: "RSI (14)",
      value: data.rsi,
      format: (v: number) => v.toFixed(1),
      status: getIndicatorStatus(data.rsi, 70, 30, true),
      desc:
        data.rsi > 70
          ? "🔥 Ação muito comprada! Risco de queda"
          : data.rsi < 30
            ? "💎 Ação muito vendida! Oportunidade"
            : "✅ Zona saudável",
    },
  ];

  if (data.mfi !== undefined) {
    indicators.push({
      name: "MFI",
      value: data.mfi,
      format: (v: number) => v.toFixed(1),
      status: getIndicatorStatus(data.mfi, 80, 20, true),
      desc:
        data.mfi > 80
          ? "🔥 Pressão compradora no limite"
          : data.mfi < 20
            ? "💎 Volume de compra favorável"
            : "✅ Fluxo de dinheiro equilibrado",
    });
  }

  if (data.stochK !== undefined) {
    indicators.push({
      name: "Estocástico %K",
      value: data.stochK,
      format: (v: number) => v.toFixed(1),
      status: getIndicatorStatus(data.stochK, 80, 20, true),
      desc:
        data.stochK > 80
          ? "⚠️ Possível topo de curto prazo"
          : data.stochK < 20
            ? "📈 Possível fundo de curto prazo"
            : "↔️ Movimento lateral",
    });
  }

  if (data.stochD !== undefined && data.stochK !== undefined) {
    indicators.push({
      name: "Estocástico %D",
      value: data.stochD,
      format: (v: number) => v.toFixed(1),
      status: getIndicatorStatus(data.stochD, 80, 20, true),
      desc:
        data.stochD > data.stochK
          ? "📉 Sinal de venda (cruzamento)"
          : "📈 Sinal de compra (cruzamento)",
    });
  }

  return indicators;
};

const buildTrendIndicators = (
  data: AdvancedIndicatorsData,
): IndicatorItem[] => {
  const indicators: IndicatorItem[] = [
    {
      name: "MACD",
      value: data.macd,
      format: (v: number) => v.toFixed(3),
      status: getIndicatorStatus(data.macd, 0.001, -0.001),
      desc:
        data.macd > 0
          ? "📈 Tendência de ALTA em andamento"
          : "📉 Tendência de BAIXA em andamento",
    },
    {
      name: "MACD Signal",
      value: data.macdSignal,
      format: (v: number) => v.toFixed(3),
      status: getIndicatorStatus(data.macd - data.macdSignal, 0, 0),
      desc:
        data.macd > data.macdSignal
          ? "🟢 MACD acima do sinal = momento de ALTA"
          : "🔴 MACD abaixo do sinal = momento de BAIXA",
    },
    {
      name: "MACD Histograma",
      value: data.macdHistogram,
      format: (v: number) => v.toFixed(3),
      status: getIndicatorStatus(data.macdHistogram, 0.001, -0.001),
      desc:
        data.macdHistogram > 0
          ? "📊 Força da alta aumentando"
          : "📊 Força da baixa aumentando",
    },
  ];

  if (data.adx !== undefined) {
    const adxStatus: IndicatorStatus =
      data.adx > 25
        ? (data.plusDI ?? 0) > (data.minusDI ?? 0)
          ? "bullish"
          : "bearish"
        : "neutral";

    const adxDesc =
      data.adx < 20
        ? "😴 Mercado sem tendência definida (lateralizado)"
        : data.adx < 40
          ? "💪 Tendência moderada - bom para operar"
          : "🚀 Tendência muito forte - cuidado com reversões";

    indicators.push({
      name: "ADX",
      value: data.adx,
      format: (v: number) => v.toFixed(1),
      status: adxStatus,
      desc: adxDesc,
    });
  }

  if (data.plusDI !== undefined && data.minusDI !== undefined) {
    const diDiff = data.plusDI - data.minusDI;
    indicators.push({
      name: "+DI / -DI",
      value: diDiff,
      format: () => `${data.plusDI!.toFixed(1)} / ${data.minusDI!.toFixed(1)}`,
      status: getIndicatorStatus(diDiff, 5, -5),
      desc:
        diDiff > 5
          ? "🐂 Compradores dominando o mercado"
          : diDiff < -5
            ? "🐻 Vendedores dominando o mercado"
            : "⚖️ Equilíbrio entre compradores e vendedores",
    });
  }

  return indicators;
};

const buildMovingAverages = (data: AdvancedIndicatorsData): IndicatorItem[] => {
  const indicators: IndicatorItem[] = [];

  if (data.ema9 !== undefined) {
    indicators.push({
      name: "EMA 9",
      value: data.ema9,
      format: (v: number) => `R$ ${v.toFixed(2)}`,
      status: getIndicatorStatus(data.price - data.ema9, 0, 0),
      desc:
        data.price > data.ema9
          ? "🚀 Preço acima da média rápida (força no curto prazo)"
          : "⬇️ Preço abaixo da média rápida (fraqueza no curto prazo)",
    });
  }

  indicators.push({
    name: "SMA 20",
    value: data.sma20,
    format: (v: number) => `R$ ${v.toFixed(2)}`,
    status: getIndicatorStatus(data.price - data.sma20, 0, 0),
    desc:
      data.distSma20 !== undefined
        ? `${data.distSma20 > 0 ? "📈" : "📉"} Preço está ${Math.abs(data.distSma20).toFixed(1)}% ${data.distSma20 > 0 ? "acima" : "abaixo"} da média`
        : data.price > data.sma20
          ? "📈 Acima da média de 20 dias"
          : "📉 Abaixo da média de 20 dias",
  });

  const goldenCross = data.sma20 > data.sma50;
  indicators.push({
    name: "SMA 50",
    value: data.sma50,
    format: (v: number) => `R$ ${v.toFixed(2)}`,
    status: getIndicatorStatus(data.price - data.sma50, 0, 0),
    desc: goldenCross
      ? "🌟 GOLDEN CROSS ativo! (SMA20 > SMA50 = sinal de alta)"
      : "💀 DEATH CROSS ativo! (SMA20 < SMA50 = sinal de baixa)",
  });

  if (data.sma200 !== undefined) {
    indicators.push({
      name: "SMA 200",
      value: data.sma200,
      format: (v: number) => `R$ ${v.toFixed(2)}`,
      status: getIndicatorStatus(data.price - data.sma200, 0, 0),
      desc:
        data.price > data.sma200
          ? "🎯 Tendência de LONGO PRAZO é de ALTA"
          : "⚠️ Tendência de LONGO PRAZO é de BAIXA",
    });
  }

  return indicators;
};

const buildVolatilityVolume = (
  data: AdvancedIndicatorsData,
): IndicatorItem[] => {
  const indicators: IndicatorItem[] = [
    {
      name: "ATR",
      value: data.atr,
      format: (v: number) => `R$ ${v.toFixed(2)}`,
      status: "neutral" as IndicatorStatus,
      desc:
        data.volatility !== undefined
          ? `📊 Volatilidade: ${data.volatility.toFixed(1)}% - ${data.volatility > 3 ? "Mercado agitado, movimentos bruscos" : "Mercado calmo, movimentos suaves"}`
          : "📊 Referência para calcular stop loss",
    },
  ];

  if (data.bbPosition !== undefined) {
    let bbDesc = "";
    if (data.bbPosition > 100) {
      bbDesc =
        "🚨 ROMPIMENTO SUPERIOR! Preço rompeu a banda - pode indicar força ou exaustão";
    } else if (data.bbPosition > 80) {
      bbDesc = "⚠️ Próximo ao topo da banda - cuidado com correção";
    } else if (data.bbPosition < 0) {
      bbDesc =
        "🚨 ROMPIMENTO INFERIOR! Preço rompeu a banda - pode indicar fraqueza ou oportunidade";
    } else if (data.bbPosition < 20) {
      bbDesc = "💎 Próximo ao fundo da banda - possível oportunidade";
    } else {
      bbDesc = "✅ Preço no meio das bandas - movimento normal";
    }

    indicators.push({
      name: "Bollinger Band",
      value: data.bbPosition,
      format: (v: number) => `${v.toFixed(1)}%`,
      status: getIndicatorStatus(data.bbPosition, 80, 20, true),
      desc: bbDesc,
    });
  }

  if (data.volumeRatio !== undefined) {
    let volDesc = "";
    if (data.volumeRatio > 2) {
      volDesc =
        "🔥 VOLUME EXPLOSIVO! Muito interesse no ativo - movimento significativo";
    } else if (data.volumeRatio > 1.5) {
      volDesc = "📈 Volume acima da média - movimento relevante";
    } else if (data.volumeRatio < 0.5) {
      volDesc = "😴 Volume muito baixo - cuidado com falsos sinais";
    } else {
      volDesc = "✅ Volume normal - movimento típico";
    }

    indicators.push({
      name: "Volume Ratio",
      value: data.volumeRatio,
      format: (v: number) => `${v.toFixed(2)}x a média`,
      status: getIndicatorStatus(data.volumeRatio, 1.5, 0.5),
      desc: volDesc,
    });
  }

  if (data.obvTrend !== undefined) {
    const obvStatus: IndicatorStatus =
      data.obvTrend === "BULLISH"
        ? "bullish"
        : data.obvTrend === "BEARISH"
          ? "bearish"
          : "neutral";

    const obvDesc =
      data.obvTrend === "BULLISH"
        ? "🐂 ACUMULAÇÃO - Grandes players estão ACUMULANDO"
        : data.obvTrend === "BEARISH"
          ? "🐻 DISTRIBUIÇÃO - Grandes players estão DISTRIBUINDO"
          : "↔️ Sem direção clara dos grandes players";

    indicators.push({
      name: "OBV Trend",
      value: 0,
      format: () =>
        data.obvTrend === "BULLISH"
          ? "Acumulação"
          : data.obvTrend === "BEARISH"
            ? "Distribuição"
            : "Neutro",
      status: obvStatus,
      desc: obvDesc,
    });
  }

  return indicators;
};

const getSectionSummary = (
  indicators: IndicatorItem[],
): { status: IndicatorStatus; message: string } => {
  if (indicators.length === 0) return { status: "neutral", message: "" };

  const bullishCount = indicators.filter((i) => i.status === "bullish").length;
  const bearishCount = indicators.filter((i) => i.status === "bearish").length;
  const total = indicators.length;

  if (bullishCount > total * 0.6)
    return {
      status: "bullish",
      message: `${bullishCount} de ${total} indicadores positivos`,
    };
  if (bearishCount > total * 0.6)
    return {
      status: "bearish",
      message: `${bearishCount} de ${total} indicadores negativos`,
    };
  return {
    status: "neutral",
    message: `Indicadores divididos (${bullishCount} positivos, ${bearishCount} negativos)`,
  };
};

type IndicatorSectionProps = {
  title: string;
  icon: string;
  description: string;
  indicators: IndicatorItem[];
};

const IndicatorSection = (props: IndicatorSectionProps) => {
  const { title, icon, description, indicators } = props;

  if (indicators.length === 0) return null;

  const summary = getSectionSummary(indicators);

  return (
    <div className="bg-slate-800 rounded-xl border border-slate-700 p-4">
      <div className="flex items-start justify-between mb-2">
        <h4 className="text-md font-semibold text-white flex items-center gap-2">
          {icon} {title}
        </h4>
        <span
          className={`text-xs px-2 py-1 rounded ${STATUS_BG[summary.status]} ${STATUS_COLORS[summary.status]}`}
        >
          {STATUS_ICONS[summary.status]} {STATUS_LABELS[summary.status]}
        </span>
      </div>
      <p className="text-xs text-slate-400 mb-3">{description}</p>
      <p className="text-xs text-slate-500 mb-3 italic">{summary.message}</p>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        {indicators.map((ind) => (
          <div
            key={ind.name}
            className={`p-3 rounded-lg border ${STATUS_BG[ind.status]} relative group`}
          >
            <div className="flex justify-between items-start">
              <div className="flex items-center gap-1">
                <span className="text-slate-300 text-xs font-medium">
                  {ind.name}
                </span>
                <div className="relative">
                  <Info className="w-3 h-3 text-slate-500 cursor-help" />
                  <div className="absolute left-0 bottom-full mb-2 w-48 p-2 bg-slate-900 border border-slate-600 rounded-lg shadow-xl opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all duration-200 z-50 pointer-events-none">
                    <p className="text-xs text-gray-300 leading-relaxed">
                      {INDICATOR_HELP[ind.name] || "Indicador técnico"}
                    </p>
                  </div>
                </div>
              </div>
              <span
                className={`font-mono text-sm font-bold ${STATUS_COLORS[ind.status]}`}
              >
                {ind.format(ind.value)}
              </span>
            </div>
            <div className="text-xs text-slate-400 mt-2 leading-relaxed">
              {ind.desc}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

const SECTION_DESCRIPTIONS = {
  momentum:
    "Indicam se a ação está cara/barata e a força do movimento atual. Ajudam a identificar reversões.",
  trend:
    "Mostram a direção e força da tendência. MACD positivo = alta, negativo = baixa.",
  movingAverages:
    "Médias de preço que indicam suporte, resistência e direção da tendência.",
  volatilityVolume:
    "Medem o risco (volatilidade) e o interesse dos investidores (volume).",
};

export const AdvancedIndicators = (props: AdvancedIndicatorsProps) => {
  const { data } = props;

  const momentumIndicators = buildMomentumIndicators(data);
  const trendIndicators = buildTrendIndicators(data);
  const movingAverages = buildMovingAverages(data);
  const volatilityVolume = buildVolatilityVolume(data);

  // Resumo geral
  const allIndicators = [
    ...momentumIndicators,
    ...trendIndicators,
    ...movingAverages,
    ...volatilityVolume,
  ];
  const overallSummary = getSectionSummary(allIndicators);

  return (
    <div className="space-y-4" data-testid="advanced-indicators">
      {/* Header with general summary */}
      <div className="bg-slate-800 rounded-xl border border-slate-700 p-4">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-lg font-semibold text-white flex items-center gap-2">
              📊 Indicadores Avançados
            </h3>
            <p className="text-xs text-slate-400 mt-1">
              Análise técnica detalhada para tomada de decisão
            </p>
          </div>
          <div
            className={`px-4 py-2 rounded-lg ${STATUS_BG[overallSummary.status]} text-center`}
          >
            <div className={`text-2xl ${STATUS_COLORS[overallSummary.status]}`}>
              {STATUS_ICONS[overallSummary.status]}
            </div>
            <div
              className={`text-xs font-medium ${STATUS_COLORS[overallSummary.status]}`}
            >
              {STATUS_LABELS[overallSummary.status]}
            </div>
          </div>
        </div>

        {/* Color legend */}
        <div className="flex gap-4 mt-4 pt-4 border-t border-slate-700">
          <div className="flex items-center gap-1 text-xs">
            <span className="w-3 h-3 rounded-full bg-green-500"></span>
            <span className="text-green-400">Favorável</span>
          </div>
          <div className="flex items-center gap-1 text-xs">
            <span className="w-3 h-3 rounded-full bg-red-500"></span>
            <span className="text-red-400">Desfavorável</span>
          </div>
          <div className="flex items-center gap-1 text-xs">
            <span className="w-3 h-3 rounded-full bg-yellow-500"></span>
            <span className="text-yellow-400">Neutro/Aguardar</span>
          </div>
        </div>
      </div>

      <IndicatorSection
        title="Momentum"
        icon="⚡"
        description={SECTION_DESCRIPTIONS.momentum}
        indicators={momentumIndicators}
      />
      <IndicatorSection
        title="Tendência"
        icon="📈"
        description={SECTION_DESCRIPTIONS.trend}
        indicators={trendIndicators}
      />
      <IndicatorSection
        title="Médias Móveis"
        icon="📊"
        description={SECTION_DESCRIPTIONS.movingAverages}
        indicators={movingAverages}
      />
      <IndicatorSection
        title="Volatilidade & Volume"
        icon="📉"
        description={SECTION_DESCRIPTIONS.volatilityVolume}
        indicators={volatilityVolume}
      />
    </div>
  );
};
