import {
  Shield,
  Target,
  TrendingUp,
  TrendingDown,
  Clock,
  Brain,
  BarChart3,
  Check,
  X,
  Minus,
  AlertTriangle,
  ChevronDown,
  ChevronUp,
} from "lucide-react";
import { useState } from "react";
import { formatCurrency } from "@/utils/formatters";
import type {
  StockAnalysisSummary,
  SmartTradePlan,
  SmartLongStrategy,
  SmartShortStrategy,
  SmartExitStrategy,
  SmartTradePlanContext,
  SmartTradePlanCondition,
} from "@/types";
import type { AIAnalysisResponse } from "@/services/api/stockApi";

type TradePlanCardProps = {
  analysis: StockAnalysisSummary;
  currentPrice: number;
  smartTradePlan?: SmartTradePlan;
  aiAnalysis?: AIAnalysisResponse["data"];
};

// ============================================
// SEVERITY CONFIG
// ============================================

const SEVERITY_CONFIG: Record<string, { bg: string; border: string; text: string; icon: typeof Shield }> = {
  CRITICAL: { bg: "bg-red-500/15", border: "border-red-500/40", text: "text-red-400", icon: AlertTriangle },
  WARNING: { bg: "bg-yellow-500/15", border: "border-yellow-500/40", text: "text-yellow-400", icon: AlertTriangle },
  NEUTRAL: { bg: "bg-slate-500/15", border: "border-slate-500/40", text: "text-gray-400", icon: Clock },
  POSITIVE: { bg: "bg-emerald-500/15", border: "border-emerald-500/40", text: "text-emerald-400", icon: Target },
};

// ============================================
// CONDITION ITEM
// ============================================

const ConditionItem = ({ condition }: { condition: SmartTradePlanCondition }) => {
  const Icon = condition.met ? Check : X;
  const color = condition.met ? "text-emerald-400" : "text-red-400";
  const bg = condition.met ? "bg-emerald-500/10" : "bg-red-500/10";

  return (
    <div className={`flex items-center gap-2 px-3 py-1.5 rounded ${bg}`}>
      <Icon className={`w-3.5 h-3.5 flex-shrink-0 ${color}`} />
      <span className="text-xs text-gray-300">{condition.label}</span>
    </div>
  );
};

// ============================================
// LONG STRATEGY PANEL
// ============================================

const LongStrategyPanel = ({ strategy }: { strategy: SmartLongStrategy }) => {
  const actionConfig: Record<string, { color: string; label: string }> = {
    COMPRAR: { color: "text-emerald-400", label: "ENTRADA FAVORAVEL" },
    COMPRA_CONDICIONAL: { color: "text-blue-400", label: "ENTRADA CONDICIONAL" },
    AGUARDAR: { color: "text-yellow-400", label: "AGUARDAR" },
    NAO_OPERAR: { color: "text-red-400", label: "NAO OPERAR" },
  };

  const config = actionConfig[strategy.action] ?? actionConfig.AGUARDAR;

  return (
    <div className="bg-slate-800/50 rounded-lg p-4">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          <TrendingUp className="w-4 h-4 text-emerald-400" />
          <span className="text-sm font-medium text-emerald-400">Estrategia de Entrada</span>
        </div>
        <span className={`text-xs font-bold px-2 py-0.5 rounded ${config.color} bg-slate-700/50`}>
          {config.label}
        </span>
      </div>

      <p className="text-xs text-gray-400 mb-3">{strategy.reason}</p>

      {/* Conditions */}
      {strategy.conditions.length > 0 && (
        <div className="mb-3">
          <div className="flex items-center justify-between mb-1.5">
            <span className="text-xs text-gray-500">
              Condicoes para entrada:
            </span>
            <span className={`text-xs font-bold ${
              strategy.conditionsMet >= strategy.conditionsTotal * 0.7
                ? "text-emerald-400"
                : strategy.conditionsMet >= strategy.conditionsTotal * 0.5
                  ? "text-yellow-400"
                  : "text-red-400"
            }`}>
              {strategy.conditionsMet}/{strategy.conditionsTotal}
            </span>
          </div>
          <div className="space-y-1">
            {strategy.conditions.map((c, i) => (
              <ConditionItem key={i} condition={c} />
            ))}
          </div>
        </div>
      )}

      {/* Entry Zones */}
      {strategy.entryZones.length > 0 && (
        <div className="mb-3">
          <span className="text-xs text-gray-500 block mb-1.5">Zonas de entrada (se confirmar):</span>
          <div className="space-y-1.5">
            {strategy.entryZones.map((zone, i) => (
              <div key={i} className="flex items-center justify-between bg-slate-700/30 rounded px-3 py-1.5">
                <div className="flex items-center gap-2">
                  <span className={`text-xs px-1.5 py-0.5 rounded ${
                    zone.type === "agressiva" ? "bg-red-500/20 text-red-400"
                      : zone.type === "conservadora" ? "bg-blue-500/20 text-blue-400"
                        : "bg-emerald-500/20 text-emerald-400"
                  }`}>
                    {zone.type}
                  </span>
                  <span className="text-xs text-gray-400">{zone.condition}</span>
                </div>
                <span className="text-sm font-bold text-white">{formatCurrency(zone.price)}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Invalidation */}
      {strategy.invalidation && (
        <div className="bg-red-500/10 border border-red-500/20 rounded px-3 py-1.5">
          <span className="text-xs text-red-400">
            Invalidado se: {strategy.invalidation}
          </span>
        </div>
      )}
    </div>
  );
};

// ============================================
// SHORT STRATEGY PANEL
// ============================================

const ShortStrategyPanel = ({ strategy }: { strategy: SmartShortStrategy }) => {
  if (strategy.setupQuality === "INVIAVEL") {
    return (
      <div className="bg-slate-800/50 rounded-lg p-4">
        <div className="flex items-center gap-2 mb-2">
          <TrendingDown className="w-4 h-4 text-red-400" />
          <span className="text-sm font-medium text-red-400">Estrategia Short</span>
        </div>
        <p className="text-xs text-gray-500">{strategy.reason}</p>
      </div>
    );
  }

  const qualityConfig: Record<string, { color: string; bg: string }> = {
    FORTE: { color: "text-emerald-400", bg: "bg-emerald-500/20" },
    MODERADO: { color: "text-yellow-400", bg: "bg-yellow-500/20" },
    FRACO: { color: "text-red-400", bg: "bg-red-500/20" },
  };
  const qc = qualityConfig[strategy.setupQuality] ?? qualityConfig.FRACO;

  return (
    <div className="bg-slate-800/50 rounded-lg p-4">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2">
          <TrendingDown className="w-4 h-4 text-red-400" />
          <span className="text-sm font-medium text-red-400">Estrategia Short</span>
        </div>
        <span className={`text-xs font-bold px-2 py-0.5 rounded ${qc.color} ${qc.bg}`}>
          Setup {strategy.setupQuality}
        </span>
      </div>

      <p className="text-xs text-gray-400 mb-3">{strategy.reason}</p>

      {/* Conditions */}
      {strategy.entryConditions.length > 0 && (
        <div className="space-y-1 mb-3">
          {strategy.entryConditions.map((c, i) => (
            <ConditionItem key={i} condition={c} />
          ))}
        </div>
      )}

      {/* Levels grid */}
      <div className="grid grid-cols-2 gap-2 mb-3">
        <div className="bg-blue-500/10 rounded p-2 text-center">
          <span className="text-xs text-gray-400 block">Entrada</span>
          <span className="text-sm font-bold text-white">
            {formatCurrency(strategy.entryZone.min)} - {formatCurrency(strategy.entryZone.max)}
          </span>
        </div>
        <div className="bg-red-500/10 rounded p-2 text-center">
          <span className="text-xs text-gray-400 block">Stop Loss</span>
          <span className="text-sm font-bold text-red-400">{formatCurrency(strategy.stopLoss)}</span>
        </div>
        <div className="bg-emerald-500/10 rounded p-2 text-center">
          <span className="text-xs text-gray-400 block">Alvo 1</span>
          <span className="text-sm font-bold text-emerald-400">{formatCurrency(strategy.target1)}</span>
        </div>
        <div className="bg-emerald-500/10 rounded p-2 text-center">
          <span className="text-xs text-gray-400 block">R/R</span>
          <span className={`text-sm font-bold ${
            strategy.riskReward >= 2 ? "text-emerald-400" : strategy.riskReward >= 1 ? "text-yellow-400" : "text-red-400"
          }`}>
            {strategy.riskReward.toFixed(1)}:1
          </span>
        </div>
      </div>

      {/* Short squeeze risk */}
      <div className={`text-xs px-3 py-1.5 rounded ${
        strategy.shortSqueezeRisk === "ALTO" ? "bg-red-500/10 text-red-400"
          : strategy.shortSqueezeRisk === "MEDIO" ? "bg-yellow-500/10 text-yellow-400"
            : "bg-emerald-500/10 text-emerald-400"
      }`}>
        Risco de short squeeze: {strategy.shortSqueezeRisk}
      </div>

      {/* Warnings */}
      {strategy.warnings.length > 0 && (
        <div className="mt-2 space-y-1">
          {strategy.warnings.map((w, i) => (
            <p key={i} className="text-xs text-yellow-400/80">⚠ {w}</p>
          ))}
        </div>
      )}
    </div>
  );
};

// ============================================
// EXIT STRATEGY PANEL
// ============================================

const ExitStrategyPanel = ({ strategy }: { strategy: SmartExitStrategy }) => {
  const hasSellSignals = strategy.sellSignals.length > 0;

  return (
    <div className={`rounded-lg p-4 ${hasSellSignals ? "bg-red-500/5 border border-red-500/20" : "bg-slate-800/50"}`}>
      <div className="flex items-center gap-2 mb-3">
        <Shield className="w-4 h-4 text-orange-400" />
        <span className="text-sm font-medium text-orange-400">Se voce ja tem essa acao</span>
      </div>

      {/* Key levels */}
      <div className="grid grid-cols-3 gap-2 mb-3">
        <div className="bg-slate-700/30 rounded p-2 text-center">
          <span className="text-xs text-gray-500 block">Trailing Stop</span>
          <span className="text-sm font-bold text-red-400">{formatCurrency(strategy.trailingStop)}</span>
          <span className="text-xs text-red-400/60 block">{strategy.trailingStopPct}%</span>
        </div>
        <div className="bg-slate-700/30 rounded p-2 text-center">
          <span className="text-xs text-gray-500 block">Saida parcial</span>
          <span className="text-sm font-bold text-yellow-400">{formatCurrency(strategy.partialExit.price)}</span>
          <span className="text-xs text-gray-500 block">{strategy.partialExit.percent}%</span>
        </div>
        <div className="bg-slate-700/30 rounded p-2 text-center">
          <span className="text-xs text-gray-500 block">Saida total</span>
          <span className="text-sm font-bold text-red-400">{formatCurrency(strategy.fullExit.price)}</span>
        </div>
      </div>

      {/* Sell signals */}
      {hasSellSignals && (
        <div className="mb-2">
          <span className="text-xs text-red-400 font-medium block mb-1">Sinais de venda ativos:</span>
          <div className="space-y-0.5">
            {strategy.sellSignals.map((s, i) => (
              <p key={i} className="text-xs text-red-300/80 flex items-start gap-1.5">
                <span className="text-red-400 mt-0.5">•</span>{s}
              </p>
            ))}
          </div>
        </div>
      )}

      {/* Hold conditions */}
      {strategy.holdConditions.length > 0 && (
        <div>
          <span className="text-xs text-emerald-400 font-medium block mb-1">Condicoes para manter:</span>
          <div className="space-y-0.5">
            {strategy.holdConditions.map((h, i) => (
              <p key={i} className="text-xs text-emerald-300/80 flex items-start gap-1.5">
                <span className="text-emerald-400 mt-0.5">•</span>{h}
              </p>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

// ============================================
// FALLBACK (old behavior when smartTradePlan not available)
// ============================================

const FallbackTradePlan = ({
  analysis,
  currentPrice,
}: {
  analysis: StockAnalysisSummary;
  currentPrice: number;
}) => {
  if (analysis.stopLoss <= 0 || analysis.target1 <= 0) return null;

  const stopPct = ((analysis.stopLoss - currentPrice) / currentPrice * 100).toFixed(1);
  const t1Pct = ((analysis.target1 - currentPrice) / currentPrice * 100).toFixed(1);

  return (
    <section className="mb-6">
      <div className="rounded-xl border border-slate-600 bg-slate-800/50 p-5">
        <div className="flex items-center gap-2 mb-4">
          <Target className="w-5 h-5 text-blue-400" />
          <h2 className="text-lg font-bold text-blue-400">Plano de Trade</h2>
          <span className="text-xs text-gray-500 ml-2">Plano do Sistema</span>
        </div>
        <div className="grid grid-cols-3 gap-3">
          <div className="bg-red-500/10 border border-red-500/20 rounded-lg p-3 text-center">
            <span className="text-red-400 text-xs">Stop Loss</span>
            <p className="text-white font-bold">{formatCurrency(analysis.stopLoss)}</p>
            <p className="text-red-400 text-xs">{stopPct}%</p>
          </div>
          <div className="bg-blue-500/10 border border-blue-500/20 rounded-lg p-3 text-center">
            <span className="text-blue-400 text-xs">Entrada</span>
            <p className="text-white font-bold">{formatCurrency(currentPrice)}</p>
          </div>
          <div className="bg-emerald-500/10 border border-emerald-500/20 rounded-lg p-3 text-center">
            <span className="text-emerald-400 text-xs">Alvo 1</span>
            <p className="text-white font-bold">{formatCurrency(analysis.target1)}</p>
            <p className="text-emerald-400 text-xs">+{t1Pct}%</p>
          </div>
        </div>
      </div>
    </section>
  );
};

// ============================================
// MAIN COMPONENT
// ============================================

export const TradePlanCard = ({ analysis, currentPrice, smartTradePlan, aiAnalysis }: TradePlanCardProps) => {
  const [expanded, setExpanded] = useState(true);

  // Fallback to old behavior if no smart plan
  if (!smartTradePlan) {
    return <FallbackTradePlan analysis={analysis} currentPrice={currentPrice} />;
  }

  const { context, longStrategy, shortStrategy, exitStrategy } = smartTradePlan;
  const severity = SEVERITY_CONFIG[context.severity] ?? SEVERITY_CONFIG.NEUTRAL;
  const SeverityIcon = severity.icon;

  return (
    <section className="mb-6" data-testid="smart-trade-plan">
      {/* Context Banner */}
      <div className={`rounded-t-xl border-2 ${severity.border} ${severity.bg} px-5 py-4`}>
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <SeverityIcon className={`w-6 h-6 ${severity.text}`} />
            <div>
              <h2 className={`text-lg font-bold ${severity.text}`}>{context.label}</h2>
              <p className="text-sm text-gray-400 mt-0.5">{context.description}</p>
            </div>
          </div>
          <button
            onClick={() => setExpanded(!expanded)}
            className="text-gray-400 hover:text-white transition-colors p-1"
          >
            {expanded ? <ChevronUp className="w-5 h-5" /> : <ChevronDown className="w-5 h-5" />}
          </button>
        </div>
      </div>

      {/* Strategies */}
      {expanded && (
        <div className="border-2 border-t-0 border-slate-700/50 rounded-b-xl bg-slate-900/50 p-4 space-y-4">
          {/* Long + Short side by side */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            <LongStrategyPanel strategy={longStrategy} />
            <ShortStrategyPanel strategy={shortStrategy} />
          </div>

          {/* Exit Strategy */}
          <ExitStrategyPanel strategy={exitStrategy} />
        </div>
      )}
    </section>
  );
};
