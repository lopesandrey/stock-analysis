"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import {
  Radar,
  ChevronLeft,
  ChevronRight,
  X,
  ChevronDown,
  ChevronUp,
  ShieldCheck,
  ShieldX,
  AlertTriangle,
} from "lucide-react";
import { useScanner } from "@/hooks/services/useScanner";
import { OPPORTUNITY_CONFIG } from "@/types/scanner.types";
import type { Opportunity } from "@/types/scanner.types";
import { ScannerFilters } from "./ScannerFilters";

export function OpportunityScannerPanel() {
  const [collapsed, setCollapsed] = useState(false);
  const [filterType, setFilterType] = useState("");
  const [filterSector, setFilterSector] = useState("");

  const { opportunities, total, isLoading, dismiss, trackClick, scannerRunning } = useScanner({
    type: filterType || undefined,
    sector: filterSector || undefined,
    limit: 30,
  });

  // Collapsed: thin vertical bar
  if (collapsed) {
    return (
      <aside className="w-10 flex-shrink-0 bg-slate-800 border-l border-slate-700 flex flex-col items-center py-4 h-[calc(100vh-73px)]">
        <button
          onClick={() => setCollapsed(false)}
          className="flex flex-col items-center gap-2 text-slate-400 hover:text-slate-200 transition-colors"
          title="Abrir scanner"
        >
          <ChevronLeft size={16} />
          <Radar size={16} className="text-blue-400" />
          {total > 0 && (
            <span className="text-[10px] px-1.5 py-0.5 bg-blue-500/20 text-blue-400 rounded-full font-medium">
              {total}
            </span>
          )}
        </button>
      </aside>
    );
  }

  return (
    <aside className="w-[300px] flex-shrink-0 bg-slate-800 border-l border-slate-700 flex flex-col h-[calc(100vh-73px)]">
      {/* Header */}
      <div className="px-3 py-3 border-b border-slate-700 flex-shrink-0">
        <div className="flex items-center justify-between mb-2">
          <div className="flex items-center gap-2">
            <Radar size={15} className="text-blue-400" />
            <h2 className="text-sm font-semibold text-white">Scanner</h2>
            <span
              className={`w-2 h-2 rounded-full ${scannerRunning ? "bg-emerald-400 animate-pulse" : "bg-slate-500"}`}
              title={scannerRunning ? "Scanner ativo" : "Scanner inativo"}
            />
            {total > 0 && (
              <span className="text-[10px] px-1.5 py-0.5 bg-blue-500/20 text-blue-400 rounded-full font-medium">
                {total}
              </span>
            )}
          </div>
          <button
            onClick={() => setCollapsed(true)}
            className="text-slate-400 hover:text-slate-300 transition-colors"
            title="Recolher"
          >
            <ChevronRight size={16} />
          </button>
        </div>
        <ScannerFilters
          selectedType={filterType}
          selectedSector={filterSector}
          onTypeChange={setFilterType}
          onSectorChange={setFilterSector}
        />
      </div>

      {/* Cards list */}
      <div className="flex-1 overflow-y-auto">
        {isLoading && total === 0 ? (
          <div className="p-4 flex items-center gap-2">
            <Radar size={14} className="text-blue-400 animate-spin" />
            <span className="text-xs text-slate-400">Buscando...</span>
          </div>
        ) : total === 0 ? (
          <div className="p-4 text-center">
            <p className="text-xs text-slate-500">
              Nenhuma oportunidade no momento
            </p>
          </div>
        ) : (
          <div className="flex flex-col gap-2 p-2">
            {opportunities.map((opp) => (
              <ScannerCard
                key={opp.id}
                opportunity={opp}
                onDismiss={dismiss}
                onTrackClick={trackClick}
              />
            ))}
          </div>
        )}
      </div>
    </aside>
  );
}

// ---- Card component (inline, adapted for sidebar) ----

const DEFAULT_CONFIG = {
  label: "Oportunidade",
  color: "text-blue-400",
  bgColor: "bg-blue-500/15",
  borderColor: "border-blue-500/30",
};

function ScannerCard({
  opportunity,
  onDismiss,
  onTrackClick,
}: {
  opportunity: Opportunity;
  onDismiss: (id: number) => void;
  onTrackClick: (id: number) => void;
}) {
  const router = useRouter();
  const [expanded, setExpanded] = useState(false);
  const config =
    OPPORTUNITY_CONFIG[opportunity.opportunity_type] ?? DEFAULT_CONFIG;

  const handleClick = () => {
    onTrackClick(opportunity.id);
    router.push(`/analysis/${opportunity.symbol}?interval=1d`);
  };

  const handleDismiss = (e: React.MouseEvent) => {
    e.stopPropagation();
    e.preventDefault();
    onDismiss(opportunity.id);
  };

  const toggleExpand = (e: React.MouseEvent) => {
    e.stopPropagation();
    setExpanded(!expanded);
  };

  const timeAgo = getTimeAgo(opportunity.detected_at);

  return (
    <div
      onClick={handleClick}
      className={`rounded-lg border cursor-pointer bg-slate-800/80 hover:bg-slate-700/60 transition-colors duration-150 ${config.borderColor}`}
    >
      <div className="p-2.5">
        {/* Row 1: badge + ticker + dismiss */}
        <div className="flex items-center justify-between mb-1.5">
          <div className="flex items-center gap-1.5 min-w-0">
            <span
              className={`text-[10px] font-semibold px-1.5 py-0.5 rounded whitespace-nowrap ${config.bgColor} ${config.color}`}
            >
              {config.label}
            </span>
            <span className="text-white font-bold text-xs">
              {opportunity.symbol}
            </span>
            {opportunity.urgency === "HIGH" && (
              <span className="text-[10px] font-semibold px-1 py-0.5 rounded bg-amber-500/20 text-amber-400">
                !
              </span>
            )}
          </div>
          <button
            onClick={handleDismiss}
            className="text-slate-500 hover:text-red-400 transition-colors p-0.5 rounded hover:bg-slate-700/50"
            title="Remover"
          >
            <X size={12} />
          </button>
        </div>

        {/* Row 2: price + time */}
        <div className="flex items-center justify-between mb-1.5">
          <span className="text-slate-400 text-[11px] truncate">
            {opportunity.name}
          </span>
          <div className="flex items-center gap-2 flex-shrink-0">
            {opportunity.price != null && opportunity.price > 0 && (
              <span className="text-slate-300 text-[11px] font-medium">
                R${opportunity.price.toFixed(2)}
              </span>
            )}
            <span className="text-[10px] text-slate-500">{timeAgo}</span>
          </div>
        </div>

        {/* Title */}
        {opportunity.title && (
          <p className="text-slate-200 text-[11px] font-medium mb-1">
            {opportunity.title}
          </p>
        )}

        {/* Description - collapsible */}
        {opportunity.description && (
          <div className="mb-1.5">
            <p
              className={`text-slate-400 text-[11px] leading-relaxed ${expanded ? "" : "line-clamp-2"}`}
            >
              {opportunity.description}
            </p>
            <button
              onClick={toggleExpand}
              className="flex items-center gap-0.5 text-[10px] text-blue-400 hover:text-blue-300 mt-0.5"
            >
              {expanded ? (
                <>Ver menos <ChevronUp size={10} /></>
              ) : (
                <>Ver mais <ChevronDown size={10} /></>
              )}
            </button>
          </div>
        )}

        {/* Signals */}
        {opportunity.signals && opportunity.signals.length > 0 && (
          <div className="flex flex-wrap gap-1 mb-1.5">
            {opportunity.signals.slice(0, 3).map((signal, i) => (
              <span
                key={i}
                className="text-[10px] px-1.5 py-0.5 bg-slate-700/80 text-slate-400 rounded"
              >
                {signal}
              </span>
            ))}
          </div>
        )}

        {/* Footer - System Validation */}
        <div className="flex items-center gap-2 pt-1 border-t border-slate-700/40">
          <span className="text-[10px] text-slate-500">
            {Math.round(opportunity.confidence * 100)}% confianca
          </span>
          <SystemValidationBadge opportunity={opportunity} />
        </div>
      </div>
    </div>
  );
}

// ---- System Validation Badge ----

function SystemValidationBadge({ opportunity }: { opportunity: Opportunity }) {
  const status = opportunity.system_validation_status;
  const score = opportunity.system_validation_score;
  const summary = opportunity.system_validation_summary;

  if (!status || status === "PENDING") {
    return (
      <span className="text-[10px] text-slate-600">&mdash;</span>
    );
  }

  const configs = {
    VALIDATED: {
      icon: ShieldCheck,
      color: "text-emerald-400",
      label: "Validado",
    },
    WARNING: {
      icon: AlertTriangle,
      color: "text-amber-400",
      label: "Alerta",
    },
    REJECTED: {
      icon: ShieldX,
      color: "text-red-400",
      label: "Rejeitado",
    },
  } as const;

  const cfg = configs[status];
  if (!cfg) return null;

  const Icon = cfg.icon;

  return (
    <span
      className={`flex items-center gap-0.5 text-[10px] ${cfg.color} cursor-help`}
      title={summary || undefined}
    >
      <Icon size={10} />
      {cfg.label} {score != null ? `${score}` : ""}
    </span>
  );
}

function getTimeAgo(dateStr: string): string {
  const now = new Date();
  const date = new Date(dateStr + "Z");
  const diffMs = now.getTime() - date.getTime();
  const diffMin = Math.floor(diffMs / 60000);

  if (diffMin < 1) return "agora";
  if (diffMin < 60) return `${diffMin}min`;
  const diffH = Math.floor(diffMin / 60);
  if (diffH < 24) return `${diffH}h`;
  return `${Math.floor(diffH / 24)}d`;
}
