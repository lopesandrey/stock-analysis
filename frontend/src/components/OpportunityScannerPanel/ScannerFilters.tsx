"use client";

const OPPORTUNITY_OPTIONS = [
  { value: "", label: "Todos os tipos" },
  { value: "WYCKOFF_SPRING", label: "Teste de fundo" },
  { value: "REGIME_TRANSITION", label: "Inicio de alta" },
  { value: "BULLISH_FVG_SUPPORT", label: "Zona de entrada" },
  { value: "VOLUME_BREAKOUT", label: "Rompimento" },
  { value: "INSTITUTIONAL_ACCUMULATION", label: "Acumulacao institucional" },
  { value: "BOS_CONFLUENCE", label: "Sinais de alta" },
  { value: "OVERSOLD_DIVERGENCE", label: "Sobrevenda" },
  { value: "SMART_MONEY_DIVERGENCE", label: "Fluxo institucional" },
];

const SECTOR_OPTIONS = [
  { value: "", label: "Todos os setores" },
  { value: "Energia", label: "Energia" },
  { value: "Bancos", label: "Bancos" },
  { value: "Mineração", label: "Mineracao" },
  { value: "Varejo", label: "Varejo" },
  { value: "Saúde", label: "Saude" },
  { value: "Tecnologia", label: "Tecnologia" },
  { value: "Indústria", label: "Industria" },
  { value: "Financeiro", label: "Financeiro" },
];

interface ScannerFiltersProps {
  selectedType: string;
  selectedSector: string;
  onTypeChange: (type: string) => void;
  onSectorChange: (sector: string) => void;
}

export function ScannerFilters({
  selectedType,
  selectedSector,
  onTypeChange,
  onSectorChange,
}: ScannerFiltersProps) {
  return (
    <div className="flex flex-col gap-1.5">
      <select
        value={selectedType}
        onChange={(e) => onTypeChange(e.target.value)}
        className="w-full bg-slate-700 text-slate-300 text-xs rounded px-2 py-1 border border-slate-600 focus:outline-none focus:border-blue-500 truncate"
      >
        {OPPORTUNITY_OPTIONS.map((opt) => (
          <option key={opt.value} value={opt.value}>
            {opt.label}
          </option>
        ))}
      </select>

      <select
        value={selectedSector}
        onChange={(e) => onSectorChange(e.target.value)}
        className="w-full bg-slate-700 text-slate-300 text-xs rounded px-2 py-1 border border-slate-600 focus:outline-none focus:border-blue-500 truncate"
      >
        {SECTOR_OPTIONS.map((opt) => (
          <option key={opt.value} value={opt.value}>
            {opt.label}
          </option>
        ))}
      </select>
    </div>
  );
}
