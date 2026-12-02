import { Filter } from "lucide-react";
import type { SidebarSectorFilterProps } from "./SidebarSectorFilter.types";

export const SidebarSectorFilter = (props: SidebarSectorFilterProps) => {
  const { sectorFilter, sectors, onSectorFilterChange } = props;

  return (
    <div
      className="px-4 py-3 border-b border-slate-700"
      data-testid="sidebar-sector-filter"
    >
      <label className="text-xs font-semibold text-gray-400 uppercase mb-2 block">
        Filtrar por Setor
      </label>
      <div className="relative">
        <Filter className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400 pointer-events-none" />
        <select
          value={sectorFilter}
          onChange={(e) => onSectorFilterChange(e.target.value)}
          className="w-full pl-10 pr-4 py-2 bg-slate-700 border border-slate-600 rounded-lg text-white focus:outline-none focus:border-blue-500 text-sm appearance-none cursor-pointer"
          data-testid="sidebar-sector-select"
        >
          {sectors.map((sector) => (
            <option key={sector} value={sector}>
              {sector}
            </option>
          ))}
        </select>
      </div>
    </div>
  );
};
