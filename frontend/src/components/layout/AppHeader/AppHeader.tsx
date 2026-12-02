import Link from "next/link";
import { RefreshCw, Clock, BarChart3, Briefcase } from "lucide-react";
import type { AppHeaderProps } from "./AppHeader.types";
import type { TimeframeInterval } from "@/types";
import { UserMenu } from "@/components/auth";

export const AppHeader = (props: AppHeaderProps) => {
  const {
    stocksCount,
    timestamp,
    selectedInterval,
    timeframeOptions,
    onIntervalChange,
    onRefresh,
    isRefreshing = false,
  } = props;

  const formattedDate = timestamp
    ? new Date(timestamp).toLocaleString("pt-BR")
    : "-";

  return (
    <header
      className="bg-slate-800 border-b border-slate-700 flex-shrink-0"
      data-testid="app-header"
    >
      <div className="px-4 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <h1 className="text-xl font-bold text-white flex items-center gap-2">
              📊 B3 Stock Analysis
            </h1>
            <Link
              href="/dashboard"
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-700 hover:bg-slate-600 text-slate-300 hover:text-white text-sm transition-colors"
            >
              <BarChart3 className="w-4 h-4" />
              Dashboard
            </Link>
            <Link
              href="/portfolio"
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-700 hover:bg-slate-600 text-slate-300 hover:text-white text-sm transition-colors"
            >
              <Briefcase className="w-4 h-4" />
              Portfolio
            </Link>
            {isRefreshing && (
              <span className="text-xs text-blue-400 animate-pulse">
                Atualizando...
              </span>
            )}
          </div>

          <div className="flex items-center gap-4">
            <div className="relative">
              <Clock className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400 pointer-events-none" />
              <select
                value={selectedInterval}
                onChange={(e) =>
                  onIntervalChange(e.target.value as TimeframeInterval)
                }
                className="pl-10 pr-4 py-2 bg-slate-700 border border-slate-600 rounded-lg text-white focus:outline-none focus:border-blue-500 appearance-none cursor-pointer text-sm"
                data-testid="header-timeframe-select"
                disabled={isRefreshing}
              >
                {timeframeOptions.map((option) => (
                  <option key={option.value} value={option.value}>
                    {option.label}
                  </option>
                ))}
              </select>
            </div>

            <div className="text-right text-sm hidden md:block">
              <p className="text-gray-400">{stocksCount} ações</p>
              <p className="text-gray-500 text-xs">{formattedDate}</p>
            </div>

            <button
              onClick={onRefresh}
              disabled={isRefreshing}
              className={`p-2 bg-slate-700 text-gray-300 rounded-lg transition-colors ${
                isRefreshing
                  ? "opacity-50 cursor-not-allowed"
                  : "hover:bg-slate-600"
              }`}
              data-testid="header-refresh-button"
            >
              <RefreshCw
                className={`w-5 h-5 ${isRefreshing ? "animate-spin" : ""}`}
              />
            </button>

            {/* User menu with logout */}
            <UserMenu />
          </div>
        </div>
      </div>
    </header>
  );
};
