export type SidebarActionsProps = {
  selectedCount: number;
  totalCount: number;
  isAllSelected: boolean;
  isAnalyzing: boolean;
  onSelectAll: () => void;
  onAnalyze: () => void;
};
