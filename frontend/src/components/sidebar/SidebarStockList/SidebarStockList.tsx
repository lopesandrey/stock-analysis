import Link from "next/link";
import { CheckSquare, Square, ChevronRight, ChevronLeft } from "lucide-react";
import { formatCurrency } from "@/utils";
import type { SidebarStockListProps } from "./SidebarStockList.types";

function getPageNumbers(current: number, total: number): (number | "...")[] {
  if (total <= 5) {
    return Array.from({ length: total }, (_, i) => i + 1);
  }

  const pages: (number | "...")[] = [1];

  const rangeStart = Math.max(2, current - 1);
  const rangeEnd = Math.min(total - 1, current + 1);

  if (rangeStart > 2) pages.push("...");

  for (let i = rangeStart; i <= rangeEnd; i++) {
    pages.push(i);
  }

  if (rangeEnd < total - 1) pages.push("...");

  pages.push(total);

  return pages;
}

export const SidebarStockList = (props: SidebarStockListProps) => {
  const { stocks, selectedTickers, onToggleStock, currentPage, totalPages, onPageChange } = props;

  if (stocks.length === 0) {
    return (
      <div
        className="flex-1 flex items-center justify-center p-4"
        data-testid="sidebar-stock-list-empty"
      >
        <p className="text-gray-500 text-sm text-center">
          Nenhuma ação encontrada
        </p>
      </div>
    );
  }

  const pageNumbers = getPageNumbers(currentPage, totalPages);

  return (
    <div className="flex-1 flex flex-col overflow-hidden" data-testid="sidebar-stock-list">
      <div className="px-4 py-2 bg-slate-700/50">
        <span className="text-xs font-semibold text-gray-400 uppercase">
          Ações ({stocks.length})
        </span>
      </div>

      <ul className="flex-1 overflow-y-auto divide-y divide-slate-700/50">
        {stocks.map((stock) => {
          const isSelected = selectedTickers.has(stock.ticker);

          return (
            <li
              key={stock.ticker}
              className={`hover:bg-slate-700/30 transition-colors ${
                isSelected ? "bg-blue-500/10" : ""
              }`}
            >
              <div className="flex items-center gap-2 px-4 py-2">
                <button
                  onClick={() => onToggleStock(stock.ticker)}
                  className="text-gray-400 hover:text-blue-400 transition-colors flex-shrink-0"
                  data-testid={`stock-checkbox-${stock.ticker}`}
                >
                  {isSelected ? (
                    <CheckSquare className="w-4 h-4 text-blue-500" />
                  ) : (
                    <Square className="w-4 h-4" />
                  )}
                </button>

                <div
                  className="flex-1 min-w-0 cursor-pointer"
                  onClick={() => onToggleStock(stock.ticker)}
                >
                  <div className="flex items-center justify-between">
                    <span className="font-semibold text-white text-sm">
                      {stock.ticker}
                    </span>
                    <span className="text-gray-300 text-sm">
                      {formatCurrency(stock.price)}
                    </span>
                  </div>
                  <p className="text-xs text-gray-500 truncate">{stock.name}</p>
                </div>

                <Link
                  href={`/analysis/${stock.ticker}`}
                  className="text-gray-400 hover:text-blue-400 transition-colors flex-shrink-0"
                  data-testid={`stock-link-${stock.ticker}`}
                >
                  <ChevronRight className="w-4 h-4" />
                </Link>
              </div>
            </li>
          );
        })}
      </ul>

      {totalPages > 1 && (
        <div className="flex items-center justify-center gap-1 px-4 py-2 bg-slate-800/50 border-t border-slate-700/50">
          <button
            onClick={() => onPageChange(currentPage - 1)}
            disabled={currentPage <= 1}
            className="p-1 rounded text-gray-400 hover:text-white hover:bg-slate-700 disabled:opacity-30 disabled:cursor-not-allowed transition-colors"
            aria-label="Página anterior"
          >
            <ChevronLeft className="w-4 h-4" />
          </button>

          {pageNumbers.map((page, idx) =>
            page === "..." ? (
              <span key={`ellipsis-${idx}`} className="px-1 text-gray-500 text-xs">
                ...
              </span>
            ) : (
              <button
                key={page}
                onClick={() => onPageChange(page)}
                className={`min-w-[28px] h-7 rounded text-xs font-medium transition-colors ${
                  page === currentPage
                    ? "bg-blue-600 text-white"
                    : "text-gray-400 hover:text-white hover:bg-slate-700"
                }`}
              >
                {page}
              </button>
            ),
          )}

          <button
            onClick={() => onPageChange(currentPage + 1)}
            disabled={currentPage >= totalPages}
            className="p-1 rounded text-gray-400 hover:text-white hover:bg-slate-700 disabled:opacity-30 disabled:cursor-not-allowed transition-colors"
            aria-label="Próxima página"
          >
            <ChevronRight className="w-4 h-4" />
          </button>
        </div>
      )}
    </div>
  );
};
