/**
 * VerdictSection - Technical verdict with category score bars and natural language summary
 */
import { Activity } from "lucide-react";
import type { CategoryScores } from "@/types";

type VerdictSectionProps = {
  score: number;
  confidence: number;
  recommendation: string;
  trend: string;
  trendStrength: string;
  categoryScores?: CategoryScores;
};

const CATEGORY_CONFIG: { key: keyof CategoryScores; label: string; icon: string }[] = [
  { key: "trend", label: "Tendencia", icon: "📈" },
  { key: "momentum", label: "Momentum", icon: "⚡" },
  { key: "volume", label: "Volume", icon: "📊" },
  { key: "volatility", label: "Volatilidade", icon: "🌊" },
  { key: "patterns", label: "Padroes", icon: "🔍" },
];

function getBarColor(value: number): string {
  if (value >= 70) return "bg-emerald-500";
  if (value >= 50) return "bg-blue-500";
  if (value >= 35) return "bg-yellow-500";
  return "bg-red-500";
}

function getBarTextColor(value: number): string {
  if (value >= 70) return "text-emerald-400";
  if (value >= 50) return "text-blue-400";
  if (value >= 35) return "text-yellow-400";
  return "text-red-400";
}

function generateVerdict(
  score: number,
  trend: string,
  trendStrength: string,
  confidence: number,
  categoryScores?: CategoryScores,
): string {
  const parts: string[] = [];

  // Trend context
  if (trend === "ALTA") {
    parts.push(`Ativo em tendencia de alta ${trendStrength?.toLowerCase() || ""}.`);
  } else if (trend === "BAIXA") {
    parts.push(`Ativo em tendencia de baixa ${trendStrength?.toLowerCase() || ""}.`);
  } else {
    parts.push("Ativo sem tendencia definida, lateralizando.");
  }

  // Category insights
  if (categoryScores) {
    const strong = Object.entries(categoryScores)
      .filter(([, v]) => v >= 65)
      .map(([k]) => k);
    const weak = Object.entries(categoryScores)
      .filter(([, v]) => v < 35)
      .map(([k]) => k);

    const labelMap: Record<string, string> = {
      trend: "tendencia",
      momentum: "momentum",
      volume: "volume",
      volatility: "volatilidade",
      patterns: "padroes",
    };

    if (strong.length > 0) {
      parts.push(`Pontos fortes: ${strong.map(k => labelMap[k] || k).join(", ")}.`);
    }
    if (weak.length > 0) {
      parts.push(`Atencao em: ${weak.map(k => labelMap[k] || k).join(", ")}.`);
    }
  }

  // Confidence
  if (confidence >= 70) {
    parts.push("Alta concordancia entre indicadores.");
  } else if (confidence < 45) {
    parts.push("Indicadores divergentes, sinal menos confiavel.");
  }

  // Score verdict
  if (score >= 70) {
    parts.push("Cenario tecnico favoravel para entrada.");
  } else if (score >= 55) {
    parts.push("Cenario moderadamente positivo, operar com cautela.");
  } else if (score >= 40) {
    parts.push("Sinais mistos, aguardar melhor configuracao.");
  } else {
    parts.push("Cenario desfavoravel, evitar novas entradas.");
  }

  return parts.join(" ");
}

export const VerdictSection = (props: VerdictSectionProps) => {
  const { score, confidence, recommendation, trend, trendStrength, categoryScores } = props;

  const verdict = generateVerdict(score, trend, trendStrength, confidence, categoryScores);

  return (
    <div className="bg-slate-800/50 rounded-lg p-4">
      <div className="flex items-center gap-3 mb-3">
        <Activity className="w-5 h-5 text-blue-400" />
        <p className="text-blue-400 font-medium">Veredicto Tecnico</p>
      </div>

      {/* Natural language verdict */}
      <p className="text-gray-300 text-sm leading-relaxed mb-4">
        {verdict}
      </p>

      {/* Category score bars */}
      {categoryScores && (
        <div className="space-y-2">
          {CATEGORY_CONFIG.map(({ key, label, icon }) => {
            const value = categoryScores[key] ?? 0;
            return (
              <div key={key} className="flex items-center gap-3">
                <span className="text-sm w-6 text-center">{icon}</span>
                <span className="text-gray-400 text-xs w-24">{label}</span>
                <div className="flex-1 h-2.5 bg-slate-700 rounded-full overflow-hidden">
                  <div
                    className={`h-full rounded-full transition-all ${getBarColor(value)}`}
                    style={{ width: `${Math.max(3, value)}%` }}
                  />
                </div>
                <span className={`text-xs font-bold w-8 text-right ${getBarTextColor(value)}`}>
                  {value}
                </span>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};
