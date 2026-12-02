import { Check, X, AlertTriangle } from "lucide-react";
import type { TechnicalSignalsProps } from "./TechnicalSignals.types";

const SignalList = ({
  signals,
  emptyMessage,
  color,
}: {
  signals: string[];
  emptyMessage: string;
  color: string;
}) => {
  if (signals.length === 0) {
    return <li className="text-sm text-gray-500 italic">{emptyMessage}</li>;
  }

  return (
    <>
      {signals.map((signal, index) => (
        <li
          key={index}
          className="text-sm text-gray-300 flex items-start gap-2"
        >
          <span className={`${color} mt-0.5`}>•</span>
          {signal}
        </li>
      ))}
    </>
  );
};

export const TechnicalSignals = (props: TechnicalSignalsProps) => {
  const { bullish, bearish, neutral } = props;

  return (
    <section
      className="bg-slate-800 rounded-xl border border-slate-700 p-6"
      data-testid="technical-signals"
    >
      <h2 className="text-lg font-semibold text-white mb-4">Sinais Técnicos</h2>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-emerald-500/10 rounded-lg p-4">
          <h3 className="text-emerald-400 font-semibold text-sm uppercase mb-3 flex items-center gap-2">
            <Check className="w-4 h-4" />
            Alta ({bullish.length})
          </h3>
          <ul className="space-y-2">
            <SignalList
              signals={bullish}
              emptyMessage="Nenhum sinal de alta"
              color="text-emerald-400"
            />
          </ul>
        </div>

        <div className="bg-red-500/10 rounded-lg p-4">
          <h3 className="text-red-400 font-semibold text-sm uppercase mb-3 flex items-center gap-2">
            <X className="w-4 h-4" />
            Baixa ({bearish.length})
          </h3>
          <ul className="space-y-2">
            <SignalList
              signals={bearish}
              emptyMessage="Nenhum sinal de baixa"
              color="text-red-400"
            />
          </ul>
        </div>

        <div className="bg-yellow-500/10 rounded-lg p-4">
          <h3 className="text-yellow-400 font-semibold text-sm uppercase mb-3 flex items-center gap-2">
            <AlertTriangle className="w-4 h-4" />
            Neutro ({neutral.length})
          </h3>
          <ul className="space-y-2">
            <SignalList
              signals={neutral}
              emptyMessage="Nenhum sinal neutro"
              color="text-yellow-400"
            />
          </ul>
        </div>
      </div>
    </section>
  );
};
