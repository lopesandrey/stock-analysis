import type { StockSidebarProps } from "./StockSidebar.types";

export const StockSidebar = (props: StockSidebarProps) => {
  const { children, className = "" } = props;

  return (
    <aside
      className={`w-[300px] flex-shrink-0 bg-slate-800 border-r border-slate-700 flex flex-col h-[calc(100vh-73px)] ${className}`}
      data-testid="stock-sidebar"
    >
      {children}
    </aside>
  );
};
