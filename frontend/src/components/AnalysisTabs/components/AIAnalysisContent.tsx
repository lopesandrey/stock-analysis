import { useState } from "react";
import {
  Brain,
  CheckCircle,
  XCircle,
  AlertTriangle,
  TrendingUp,
  TrendingDown,
  AlertCircle,
  Pause,
  Target,
  ChevronDown,
  ChevronUp,
  BarChart3,
  ShieldCheck,
  ShieldAlert,
  Newspaper,
} from "lucide-react";
import { Tooltip } from "@/components/ui/Tooltip";
import {
  RECOMMENDATION_ICONS,
} from "../AnalysisTabs.constants";
import {
  RECOMMENDATION_TEXT_COLOR,
} from "@/app/analysis/[ticker]/page.constants";
import type {
  Recommendation,
} from "@/app/analysis/[ticker]/page.types";
import type {
  CalculatedAnalysis,
  AIAnalysisContent as AIAnalysisContentType,
  AISetupTrade,
  AIAnalysisDeep,
} from "@/services/api/stockApi";

// Props of the main component - receives the already unpacked content
type AIAnalysisContentProps = {
  calculatedAnalysis: CalculatedAnalysis;
  aiAnalysis?: AIAnalysisContentType;
};

// Subcomponent: Main Recommendation
const MainRecommendation = ({
  recommendation,
  summary,
  confidence,
}: {
  recommendation: Recommendation;
  summary?: string;
  confidence: number;
}) => {
  const RecommendationIcon = RECOMMENDATION_ICONS[recommendation] ?? Pause;
  const bgColors: Record<string, string> = {
    COMPRA: "bg-emerald-500/20 text-emerald-400",
    VENDA: "bg-red-500/20 text-red-400",
    EVITAR: "bg-orange-500/20 text-orange-400",
    AGUARDAR: "bg-yellow-500/20 text-yellow-400",
  };

  return (
    <div className="flex items-center gap-4 mb-4">
      <div
        className={`p-3 rounded-lg ${bgColors[recommendation] ?? bgColors.AGUARDAR}`}
      >
        <RecommendationIcon className="w-8 h-8" />
      </div>
      <div className="flex-1">
        <p className="text-gray-400 text-xs">IA Recomenda:</p>
        <p className="text-xl font-bold text-white">{recommendation}</p>
        {summary && <p className="text-gray-300 text-sm">{summary}</p>}
      </div>
      <div className="text-right">
        <Tooltip content="Quão confiante a IA está em sua análise (não é certeza de lucro)">
          <p className="text-gray-400 text-xs">Consenso IA</p>
        </Tooltip>
        <p className="text-2xl font-bold text-purple-400">{confidence}%</p>
      </div>
    </div>
  );
};

// Subcomponente: CompactComparison (substitui SystemComparison + SystemAgreement)
const CompactComparison = ({
  calculatedAnalysis,
  aiRecommendation,
  aiConfidence,
  agrees,
}: {
  calculatedAnalysis: CalculatedAnalysis;
  aiRecommendation: Recommendation;
  aiConfidence: number;
  agrees?: boolean;
}) => {
  const recColor = (rec: string) => {
    switch (rec) {
      case "COMPRA": return "text-emerald-400 bg-emerald-500/20";
      case "VENDA": return "text-red-400 bg-red-500/20";
      case "EVITAR": return "text-orange-400 bg-orange-500/20";
      default: return "text-yellow-400 bg-yellow-500/20";
    }
  };

  const structureColor = (type?: string) => {
    if (type === "BULLISH") return "text-emerald-400";
    if (type === "BEARISH") return "text-red-400";
    return "text-yellow-400";
  };

  const regimeLabel = (type?: string) => {
    if (type === "TRENDING_UP") return "Alta";
    if (type === "TRENDING_DOWN") return "Baixa";
    if (type === "RANGE_BOUND") return "Lateral";
    return type ?? "";
  };

  const regimeColor = (type?: string) => {
    if (type?.includes("UP")) return "text-emerald-400";
    if (type?.includes("DOWN")) return "text-red-400";
    return "text-yellow-400";
  };

  const agreementKnown = typeof agrees !== "undefined";

  return (
    <div className="flex items-center gap-3 flex-wrap bg-slate-700/30 rounded-lg p-3 mb-4">
      {/* Sistema badge */}
      <span className={`text-xs font-medium rounded px-2 py-1 ${recColor(calculatedAnalysis.recommendation)}`}>
        Sistema: {calculatedAnalysis.recommendation} {calculatedAnalysis.score}/100
      </span>

      {/* Agreement */}
      {agreementKnown && (
        agrees ? (
          <CheckCircle className="w-4 h-4 text-emerald-400 shrink-0" />
        ) : (
          <XCircle className="w-4 h-4 text-orange-400 shrink-0" />
        )
      )}

      {/* IA badge */}
      <span className={`text-xs font-medium rounded px-2 py-1 ${recColor(aiRecommendation)}`}>
        IA: {aiRecommendation} {aiConfidence}%
      </span>

      {/* Separador */}
      {(calculatedAnalysis.structureType || calculatedAnalysis.wyckoffPhase || calculatedAnalysis.regimeType) && (
        <span className="text-slate-600 text-sm">|</span>
      )}

      {/* Context badges */}
      {calculatedAnalysis.structureType && (
        <span className={`text-xs rounded px-2 py-1 bg-slate-600/50 ${structureColor(calculatedAnalysis.structureType)}`}>
          Estrutura: {calculatedAnalysis.structureType}
        </span>
      )}
      {calculatedAnalysis.wyckoffPhase && (
        <span className="text-xs rounded px-2 py-1 bg-slate-600/50 text-purple-400">
          Wyckoff: {calculatedAnalysis.wyckoffPhase}
        </span>
      )}
      {calculatedAnalysis.regimeType && (
        <span className={`text-xs rounded px-2 py-1 bg-slate-600/50 ${regimeColor(calculatedAnalysis.regimeType)}`}>
          Regime: {regimeLabel(calculatedAnalysis.regimeType)}
        </span>
      )}
    </div>
  );
};

// Subcomponente: ReasoningSection (raciocinio + dados_chave)
const ReasoningSection = ({
  raciocinio,
  dados_chave,
}: {
  raciocinio?: string;
  dados_chave?: Array<{indicador: string; valor: string; interpretacao: string}>;
}) => {
  if (!raciocinio && (!dados_chave || dados_chave.length === 0)) return null;

  return (
    <>
      {raciocinio && (
        <div className="bg-slate-700/20 rounded-lg p-4 mb-4">
          <p className="text-gray-200 text-sm leading-relaxed">{raciocinio}</p>
        </div>
      )}
      {dados_chave && dados_chave.length > 0 && (
        <div className="flex flex-wrap gap-2 mb-4">
          {dados_chave.map((item, idx) => (
            <Tooltip key={idx} content={item.interpretacao}>
              <span className="bg-slate-600/50 rounded px-2 py-1 text-xs text-gray-300">
                <span className="text-gray-400">{item.indicador}:</span>{" "}
                <span className="text-white font-medium">{item.valor}</span>
              </span>
            </Tooltip>
          ))}
        </div>
      )}
    </>
  );
};

// Subcomponente: TradeSetupCard
const TradeSetupCard = ({ setup }: { setup?: AISetupTrade }) => {
  if (!setup || setup.tipo === "NAO_OPERAR") return null;

  const entryMin = setup.entrada_ideal?.min;
  const entryMax = setup.entrada_ideal?.max;
  const alvo1 = setup.alvo_1;
  const alvo2 = setup.alvo_2;
  const stopLoss = setup.stop_loss;

  return (
    <div className="border border-blue-500/30 bg-blue-900/10 rounded-lg p-4 mb-4">
      {/* Header */}
      <div className="flex items-center gap-2 mb-3">
        <Target className="w-4 h-4 text-blue-400" />
        <p className="text-blue-400 font-medium text-sm">Setup de Trade</p>
        <span className="text-xs rounded px-2 py-0.5 bg-blue-500/20 text-blue-300">
          {setup.tipo}
        </span>
      </div>

      {/* Grid */}
      <div className="grid grid-cols-2 gap-3 text-sm mb-3">
        {entryMin != null && entryMax != null && (
          <div>
            <p className="text-gray-400 text-xs">Entrada Ideal</p>
            <p className="text-white font-medium">
              R$ {entryMin.toFixed(2)} - R$ {entryMax.toFixed(2)}
            </p>
          </div>
        )}
        {setup.entrada_agressiva != null && (
          <div>
            <p className="text-gray-400 text-xs">Entrada Agressiva</p>
            <p className="text-white font-medium">
              R$ {setup.entrada_agressiva.toFixed(2)}
            </p>
          </div>
        )}
        {alvo1 && (
          <div>
            <p className="text-gray-400 text-xs">Alvo 1</p>
            <p className="text-emerald-400 font-medium">
              R$ {alvo1.valor?.toFixed(2)}{" "}
              {alvo1.potencial_pct != null && (
                <span className="text-emerald-400/70 text-xs">
                  (+{alvo1.potencial_pct.toFixed(1)}%)
                </span>
              )}
            </p>
          </div>
        )}
        {alvo2 && (
          <div>
            <p className="text-gray-400 text-xs">Alvo 2</p>
            <p className="text-emerald-400 font-medium">
              R$ {alvo2.valor?.toFixed(2)}{" "}
              {alvo2.potencial_pct != null && (
                <span className="text-emerald-400/70 text-xs">
                  (+{alvo2.potencial_pct.toFixed(1)}%)
                </span>
              )}
            </p>
          </div>
        )}
        {stopLoss && stopLoss.valor > 0 && (
          <div>
            <p className="text-gray-400 text-xs">Stop Loss</p>
            <p className="text-red-400 font-medium">
              R$ {stopLoss.valor.toFixed(2)}{" "}
              {stopLoss.risco_pct != null && (
                <span className="text-red-400/70 text-xs">
                  (-{Math.abs(stopLoss.risco_pct).toFixed(1)}%)
                </span>
              )}
            </p>
          </div>
        )}
        {setup.risco_recompensa != null && setup.risco_recompensa > 0 && (
          <div>
            <p className="text-gray-400 text-xs">R:R</p>
            <p className="text-white font-medium">{setup.risco_recompensa.toFixed(1)}:1</p>
          </div>
        )}
      </div>

      {/* Footer */}
      <div className="flex items-center gap-4 text-xs text-gray-400">
        {setup.tempo_estimado && setup.tempo_estimado !== "N/A" && (
          <span>Tempo: {setup.tempo_estimado}</span>
        )}
        {setup.tamanho_posicao && setup.tamanho_posicao !== "NAO_OPERAR" && (
          <span>Posicao: {setup.tamanho_posicao}</span>
        )}
      </div>
    </div>
  );
};

// Subcomponente: FundamentalInsight
const FundamentalInsight = ({
  fundamentalista,
}: {
  fundamentalista?: {
    avaliacao?: string;
    pontos_fortes?: string[];
    riscos?: string[];
    alinhamento_tecnico?: boolean | null;
  };
}) => {
  if (!fundamentalista?.avaliacao) return null;

  const aligned = fundamentalista.alinhamento_tecnico;
  const pontosFortes = fundamentalista.pontos_fortes ?? [];
  const riscos = fundamentalista.riscos ?? [];

  return (
    <div className="border border-emerald-500/30 bg-emerald-900/10 rounded-lg p-4 mb-4">
      {/* Header */}
      <div className="flex items-center gap-2 mb-3">
        <BarChart3 className="w-4 h-4 text-emerald-400" />
        <p className="text-emerald-400 font-medium text-sm">Visao Fundamentalista</p>
        {aligned != null && (
          <span
            className={`ml-auto flex items-center gap-1 text-xs rounded px-2 py-0.5 ${
              aligned
                ? "bg-emerald-500/20 text-emerald-300"
                : "bg-red-500/20 text-red-300"
            }`}
          >
            {aligned ? (
              <ShieldCheck className="w-3 h-3" />
            ) : (
              <ShieldAlert className="w-3 h-3" />
            )}
            {aligned ? "Alinhado com tecnico" : "Desalinhado do tecnico"}
          </span>
        )}
      </div>

      {/* Avaliacao */}
      <p className="text-gray-200 text-sm mb-3">{fundamentalista.avaliacao}</p>

      {/* Pontos fortes e riscos */}
      <div className="grid grid-cols-2 gap-3">
        {pontosFortes.length > 0 && (
          <div>
            <p className="text-gray-400 text-xs font-medium mb-1">Pontos Fortes</p>
            {pontosFortes.map((p, i) => (
              <p key={i} className="text-emerald-400 text-xs">
                + {p}
              </p>
            ))}
          </div>
        )}
        {riscos.length > 0 && (
          <div>
            <p className="text-gray-400 text-xs font-medium mb-1">Riscos</p>
            {riscos.map((r, i) => (
              <p key={i} className="text-orange-400 text-xs">
                - {r}
              </p>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

// Subcomponente: NewsImpact
const NewsImpact = ({
  noticias,
}: {
  noticias?: {
    sentimento_geral?: string;
    eventos_relevantes?: string[];
    impacto_na_analise?: string;
    ajuste_confianca?: number;
  };
}) => {
  if (!noticias || !noticias.sentimento_geral || noticias.sentimento_geral === "SEM_DADOS") {
    return null;
  }

  const sentimentColors: Record<string, string> = {
    POSITIVO: "bg-emerald-500/20 text-emerald-300",
    NEGATIVO: "bg-red-500/20 text-red-300",
    NEUTRO: "bg-gray-500/20 text-gray-300",
    MISTO: "bg-yellow-500/20 text-yellow-300",
  };

  const sentimentColor = sentimentColors[noticias.sentimento_geral] ?? sentimentColors.NEUTRO;
  const ajuste = noticias.ajuste_confianca ?? 0;
  const eventos = noticias.eventos_relevantes ?? [];

  return (
    <div className="border border-amber-500/30 bg-amber-900/10 rounded-lg p-4 mb-4">
      {/* Header */}
      <div className="flex items-center gap-2 mb-3">
        <Newspaper className="w-4 h-4 text-amber-400" />
        <p className="text-amber-400 font-medium text-sm">Impacto de Noticias</p>
        <span className={`text-xs rounded px-2 py-0.5 ${sentimentColor}`}>
          {noticias.sentimento_geral}
        </span>
        {ajuste !== 0 && (
          <span
            className={`ml-auto text-xs rounded px-2 py-0.5 ${
              ajuste > 0
                ? "bg-emerald-500/20 text-emerald-300"
                : "bg-red-500/20 text-red-300"
            }`}
          >
            Confianca: {ajuste > 0 ? "+" : ""}{ajuste}
          </span>
        )}
      </div>

      {/* Impact on analysis */}
      {noticias.impacto_na_analise && (
        <p className="text-gray-200 text-sm mb-3">{noticias.impacto_na_analise}</p>
      )}

      {/* Eventos relevantes */}
      {eventos.length > 0 && (
        <div>
          <p className="text-gray-400 text-xs font-medium mb-1">Eventos Relevantes</p>
          {eventos.map((evento, i) => (
            <p key={i} className="text-amber-300 text-xs">
              - {evento}
            </p>
          ))}
        </div>
      )}
    </div>
  );
};

// Subcomponent: Bullish/Bearish Scenarios
const Scenarios = ({
  bullish,
  bearish,
}: {
  bullish?: { gatilho: string; alvo: string };
  bearish?: { gatilho: string; alvo: string };
}) => (
  <div className="grid grid-cols-2 gap-3 mb-4">
    {bullish && (
      <div className="bg-emerald-500/10 border border-emerald-500/30 rounded-lg p-3">
        <p className="text-emerald-400 text-xs font-medium mb-1 flex items-center gap-1">
          <TrendingUp className="w-3 h-3" /> Cenario Bullish
        </p>
        <p className="text-gray-400 text-xs">
          Gatilho: <span className="text-white">{bullish.gatilho}</span>
        </p>
        <p className="text-gray-400 text-xs">
          Alvo: <span className="text-emerald-400">{bullish.alvo}</span>
        </p>
      </div>
    )}
    {bearish && (
      <div className="bg-red-500/10 border border-red-500/30 rounded-lg p-3">
        <p className="text-red-400 text-xs font-medium mb-1 flex items-center gap-1">
          <TrendingDown className="w-3 h-3" /> Cenario Bearish
        </p>
        <p className="text-gray-400 text-xs">
          Gatilho: <span className="text-white">{bearish.gatilho}</span>
        </p>
        <p className="text-gray-400 text-xs">
          Alvo: <span className="text-red-400">{bearish.alvo}</span>
        </p>
      </div>
    )}
  </div>
);

// Subcomponente: AIReasoning (colapsivel - analise_aprofundada)
const AIReasoning = ({ data }: { data?: AIAnalysisDeep }) => {
  const [open, setOpen] = useState(false);

  if (!data) return null;

  const cards = [
    {
      label: "Estrutura de Mercado",
      content: data.estrutura_mercado,
      render: () => (
        <>
          <p className="text-gray-300 text-xs">{data.estrutura_mercado?.avaliacao}</p>
          <p className="text-gray-500 text-xs mt-1">
            Importancia: {data.estrutura_mercado?.importancia}
          </p>
        </>
      ),
    },
    {
      label: "Wyckoff",
      content: data.wyckoff,
      render: () => (
        <>
          <p className="text-gray-300 text-xs">{data.wyckoff?.fase_interpretada}</p>
          <p className="text-gray-400 text-xs mt-1">{data.wyckoff?.implicacao}</p>
        </>
      ),
    },
    {
      label: "Regime",
      content: data.regime,
      render: () => (
        <>
          <p className="text-gray-300 text-xs">{data.regime?.avaliacao}</p>
          <p className="text-gray-500 text-xs mt-1">
            Alinhado: {data.regime?.alinhado ? "Sim" : "Nao"}
          </p>
        </>
      ),
    },
    {
      label: "Liquidez",
      content: data.liquidez,
      render: () => (
        <>
          <p className="text-gray-300 text-xs">Risco: {data.liquidez?.nivel_risco}</p>
          {data.liquidez?.zonas_atencao?.map((z, i) => (
            <p key={i} className="text-gray-400 text-xs">{z}</p>
          ))}
        </>
      ),
    },
    {
      label: "Divergencias",
      content: data.divergencias,
      render: () => (
        <>
          <p className="text-gray-300 text-xs">
            {data.divergencias?.detectadas ? "Detectadas" : "Nenhuma"}
          </p>
          <p className="text-gray-400 text-xs mt-1">{data.divergencias?.interpretacao}</p>
        </>
      ),
    },
    {
      label: "Confluencias",
      content: data.confluencias,
      render: () => (
        <>
          {data.confluencias?.positivas?.slice(0, 3).map((p, i) => (
            <p key={`p-${i}`} className="text-emerald-400 text-xs">{p}</p>
          ))}
          {data.confluencias?.negativas?.slice(0, 3).map((n, i) => (
            <p key={`n-${i}`} className="text-red-400 text-xs">{n}</p>
          ))}
        </>
      ),
    },
  ];

  const hasContent = cards.some((c) => c.content);
  if (!hasContent) return null;

  return (
    <div className="mb-4">
      <button
        onClick={() => setOpen(!open)}
        className="flex items-center gap-2 w-full text-left text-sm text-gray-400 hover:text-gray-200 transition-colors mb-2"
      >
        <Brain className="w-4 h-4 text-purple-400" />
        <span className="font-medium">Analise Aprofundada</span>
        {open ? (
          <ChevronUp className="w-4 h-4 ml-auto" />
        ) : (
          <ChevronDown className="w-4 h-4 ml-auto" />
        )}
      </button>
      {open && (
        <div className="grid grid-cols-2 gap-3">
          {cards.map((card) =>
            card.content ? (
              <div key={card.label} className="bg-slate-700/30 rounded-lg p-3">
                <p className="text-gray-400 text-xs font-medium mb-1">{card.label}</p>
                {card.render()}
              </div>
            ) : null,
          )}
        </div>
      )}
    </div>
  );
};

// Subcomponente: Alertas Criticos
const CriticalAlerts = ({
  alerts,
}: {
  alerts: Array<{ tipo: string; mensagem: string }>;
}) => (
  <div className="space-y-2 mb-4">
    {alerts.map((alerta, idx) => (
      <div
        key={idx}
        className={`rounded-lg p-3 ${
          alerta.tipo === "RISCO"
            ? "bg-red-500/10 border border-red-500/30"
            : alerta.tipo === "OPORTUNIDADE"
              ? "bg-emerald-500/10 border border-emerald-500/30"
              : "bg-yellow-500/10 border border-yellow-500/30"
        }`}
      >
        <p
          className={`text-sm font-semibold flex items-center gap-2 ${
            alerta.tipo === "RISCO"
              ? "text-red-400"
              : alerta.tipo === "OPORTUNIDADE"
                ? "text-emerald-400"
                : "text-yellow-400"
          }`}
        >
          <AlertTriangle className="w-3 h-3" />
          {alerta.tipo}
        </p>
        <p className="text-gray-300 text-sm">{alerta.mensagem}</p>
      </div>
    ))}
  </div>
);

// Subcomponent: Fallback when AI is not available
const AIUnavailableFallback = ({
  calculatedAnalysis,
}: {
  calculatedAnalysis: CalculatedAnalysis;
}) => (
  <div className="bg-slate-800/50 rounded-lg p-4">
    <div className="flex items-center gap-3 mb-3">
      <AlertCircle className="w-5 h-5 text-yellow-400" />
      <p className="text-yellow-400 font-medium">
        IA nao disponivel - Usando analise calculada
      </p>
    </div>
    <p className="text-gray-400 text-sm mb-4">
      Clique em &quot;Analisar com IA&quot; para obter uma analise detalhada
      usando inteligencia artificial.
    </p>
    <div className="grid grid-cols-3 gap-4 text-center">
      <div className="bg-slate-700/50 rounded-lg p-3">
        <Tooltip content="Direcao tecnica: >60 indica alta, <40 indica baixa">
          <p className="text-gray-400 text-xs">Tendencia</p>
        </Tooltip>
        <p className="text-2xl font-bold text-white">
          {calculatedAnalysis.score}
        </p>
      </div>
      <div className="bg-slate-700/50 rounded-lg p-3">
        <p className="text-gray-400 text-xs">Recomendacao</p>
        <p
          className={`text-lg font-bold ${
            RECOMMENDATION_TEXT_COLOR[
              calculatedAnalysis.recommendation as Recommendation
            ] ?? "text-yellow-400"
          }`}
        >
          {calculatedAnalysis.recommendation}
        </p>
      </div>
      <div className="bg-slate-700/50 rounded-lg p-3">
        <p className="text-gray-400 text-xs">Risco</p>
        <p className="text-lg font-bold text-yellow-400">
          {calculatedAnalysis.riskLevel}
        </p>
      </div>
    </div>
  </div>
);

// Componente Principal: AIAnalysisContent
export const AIAnalysisContent = (props: AIAnalysisContentProps) => {
  const { calculatedAnalysis, aiAnalysis } = props;

  if (!aiAnalysis) {
    return <AIUnavailableFallback calculatedAnalysis={calculatedAnalysis} />;
  }

  return (
    <div className="bg-slate-800/50 rounded-lg p-4">
      {/* 1. Main Recommendation (with resumo_executivo as summary) */}
      <MainRecommendation
        recommendation={aiAnalysis.recomendacao}
        summary={aiAnalysis.resumo_executivo ?? aiAnalysis.resumo}
        confidence={aiAnalysis.confianca}
      />

      {/* 2. CompactComparison */}
      <CompactComparison
        calculatedAnalysis={calculatedAnalysis}
        aiRecommendation={aiAnalysis.recomendacao}
        aiConfidence={aiAnalysis.confianca}
        agrees={aiAnalysis.concordancia_sistema}
      />

      {/* 3. ReasoningSection */}
      <ReasoningSection
        raciocinio={aiAnalysis.raciocinio}
        dados_chave={aiAnalysis.dados_chave}
      />

      {/* 4. TradeSetupCard */}
      <TradeSetupCard setup={aiAnalysis.setup_trade} />

      {/* 4.5. FundamentalInsight */}
      <FundamentalInsight fundamentalista={aiAnalysis.fundamentalista} />

      {/* 4.6. NewsImpact */}
      <NewsImpact noticias={aiAnalysis.noticias_impacto} />

      {/* 5. Scenarios */}
      {aiAnalysis.cenarios && (
        <Scenarios
          bullish={aiAnalysis.cenarios.bullish}
          bearish={aiAnalysis.cenarios.bearish}
        />
      )}

      {/* 6. AIReasoning (colapsivel) */}
      <AIReasoning data={aiAnalysis.analise_aprofundada} />

      {/* 7. CriticalAlerts */}
      {aiAnalysis.alertas_criticos &&
        aiAnalysis.alertas_criticos.length > 0 && (
          <CriticalAlerts alerts={aiAnalysis.alertas_criticos} />
        )}

      {/* Alertas Legado */}
      {aiAnalysis.alertas && aiAnalysis.alertas.length > 0 && (
        <div className="bg-orange-500/10 border border-orange-500/30 rounded-lg p-3">
          <p className="text-orange-400 text-sm font-semibold mb-2 flex items-center gap-1">
            <AlertTriangle className="w-3 h-3" />
            Alertas da IA:
          </p>
          <ul className="space-y-1">
            {aiAnalysis.alertas.map((alerta, idx) => (
              <li
                key={idx}
                className="text-gray-300 text-sm flex items-start gap-2"
              >
                <span className="text-orange-400">-</span>
                {alerta}
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
};
