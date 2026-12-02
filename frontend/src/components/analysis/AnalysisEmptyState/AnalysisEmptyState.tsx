import { BarChart3, MousePointerClick } from "lucide-react";
import type { AnalysisEmptyStateProps } from "./AnalysisEmptyState.types";

export const AnalysisEmptyState = (props: AnalysisEmptyStateProps) => {
  const { selectedCount, onAnalyze } = props;

  return (
    <div
      className="flex flex-col items-center justify-center h-full min-h-[400px] text-center"
      data-testid="analysis-empty-state"
    >
      <div className="bg-slate-800/50 rounded-full p-6 mb-6">
        <BarChart3 className="w-16 h-16 text-gray-500" />
      </div>

      <h2 className="text-xl font-semibold text-white mb-2">
        Nenhuma análise realizada
      </h2>

      <p className="text-gray-400 max-w-md mb-6">
        Selecione ações na barra lateral e clique em{" "}
        <span className="text-blue-400">&quot;Analisar&quot;</span> para ver os
        resultados da análise técnica aqui.
      </p>

      {selectedCount > 0 && onAnalyze && (
        <button
          onClick={onAnalyze}
          className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors flex items-center gap-2 font-semibold"
          data-testid="empty-state-analyze-button"
        >
          <MousePointerClick className="w-5 h-5" />
          Analisar {selectedCount} ações selecionadas
        </button>
      )}

      {selectedCount === 0 && (
        <div className="flex items-center gap-2 text-gray-500 text-sm">
          <MousePointerClick className="w-4 h-4" />
          <span>Selecione ações na lista à esquerda</span>
        </div>
      )}
    </div>
  );
};
