import { CheckSquare, BarChart3, RefreshCw } from "lucide-react";
import type { SidebarActionsProps } from "./SidebarActions.types";

export const SidebarActions = (props: SidebarActionsProps) => {
  const {
    selectedCount,
    totalCount,
    isAllSelected,
    isAnalyzing,
    onSelectAll,
    onAnalyze,
  } = props;

  return (
    <div
      className="p-4 border-t border-slate-700 bg-slate-800/50"
      data-testid="sidebar-actions"
    >
      <div className="flex items-center justify-between mb-3">
        <span className="text-xs text-gray-400">
          {selectedCount} de {totalCount} selecionadas
        </span>
        <button
          onClick={onSelectAll}
          className="text-xs text-blue-400 hover:text-blue-300 flex items-center gap-1"
          data-testid="sidebar-select-all"
        >
          <CheckSquare className="w-3 h-3" />
          {isAllSelected ? "Desmarcar" : "Selecionar"} Todos
        </button>
      </div>

      <button
        onClick={onAnalyze}
        disabled={selectedCount === 0 || isAnalyzing}
        className="w-full py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2 font-semibold"
        data-testid="sidebar-analyze-button"
      >
        {isAnalyzing ? (
          <>
            <RefreshCw className="w-4 h-4 animate-spin" />
            Analisando...
          </>
        ) : (
          <>
            <BarChart3 className="w-4 h-4" />
            Analisar {selectedCount > 0 ? `(${selectedCount})` : ""}
          </>
        )}
      </button>
    </div>
  );
};
