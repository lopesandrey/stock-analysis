/**
 * SignalsSection - Displays bullish and bearish signals
 */
import { TrendingUp, AlertCircle } from "lucide-react";

type PointsListProps = {
  title: string;
  icon: React.ElementType;
  points: string[];
  emptyMessage: string;
  colorClass: string;
};

const PointsList = ({
  title,
  icon: Icon,
  points,
  emptyMessage,
  colorClass,
}: PointsListProps) => (
  <div className="flex-1">
    <div className={`flex items-center gap-2 mb-2 ${colorClass}`}>
      <Icon className="w-4 h-4" />
      <span className="font-medium text-sm">{title}</span>
    </div>
    <ul className="space-y-1">
      {points.length > 0 ? (
        points.slice(0, 4).map((point, idx) => (
          <li
            key={idx}
            className="text-sm text-gray-300 flex items-start gap-2"
          >
            <span className={colorClass}>•</span>
            <span>{point}</span>
          </li>
        ))
      ) : (
        <li className="text-sm text-gray-500 italic">{emptyMessage}</li>
      )}
    </ul>
  </div>
);

type SignalsSectionProps = {
  bullishSignals: string[];
  bearishSignals: string[];
};

export const SignalsSection = (props: SignalsSectionProps) => {
  const { bullishSignals, bearishSignals } = props;

  return (
    <div className="bg-slate-800/50 rounded-lg p-4">
      <div className="flex gap-6">
        <PointsList
          title="Pontos Positivos"
          icon={TrendingUp}
          points={bullishSignals}
          emptyMessage="Nenhum sinal positivo identificado"
          colorClass="text-emerald-400"
        />
        <PointsList
          title="Pontos de Atenção"
          icon={AlertCircle}
          points={bearishSignals}
          emptyMessage="Nenhum alerta identificado"
          colorClass="text-red-400"
        />
      </div>
    </div>
  );
};
