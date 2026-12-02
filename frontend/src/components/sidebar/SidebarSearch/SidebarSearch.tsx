import { Search, X, RefreshCw } from "lucide-react";
import type { SidebarSearchProps } from "./SidebarSearch.types";

export const SidebarSearch = (props: SidebarSearchProps) => {
  const {
    searchInput,
    searchQuery,
    isFetching,
    onSearchInputChange,
    onSubmit,
    onClear,
  } = props;

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter") {
      onSubmit();
    }
  };

  return (
    <div className="p-4 border-b border-slate-700" data-testid="sidebar-search">
      <label className="text-xs font-semibold text-gray-400 uppercase mb-2 block">
        Buscar Ações
      </label>
      <div className="relative">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
        <input
          type="text"
          placeholder="Ex: PETR4, Vale..."
          value={searchInput}
          onChange={(e) => onSearchInputChange(e.target.value)}
          onKeyDown={handleKeyDown}
          className="w-full pl-10 pr-10 py-2 bg-slate-700 border border-slate-600 rounded-lg text-white placeholder-gray-500 focus:outline-none focus:border-blue-500 text-sm"
          data-testid="sidebar-search-input"
        />
        {isFetching && (
          <RefreshCw className="absolute right-3 top-1/2 -translate-y-1/2 w-4 h-4 text-blue-400 animate-spin" />
        )}
      </div>

      {searchQuery && (
        <div className="mt-2 flex items-center justify-between">
          <span className="text-xs text-gray-400">
            Buscando: <span className="text-blue-400">{searchQuery}</span>
          </span>
          <button
            onClick={onClear}
            className="text-xs text-gray-400 hover:text-white flex items-center gap-1"
            data-testid="sidebar-search-clear"
          >
            <X className="w-3 h-3" />
            Limpar
          </button>
        </div>
      )}
    </div>
  );
};
