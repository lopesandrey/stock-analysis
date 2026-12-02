import type { MainContentProps } from "./MainContent.types";

export const MainContent = (props: MainContentProps) => {
  const { children, className = "" } = props;

  return (
    <main
      className={`flex-1 min-w-0 overflow-y-auto p-4 sm:p-6 bg-slate-900 ${className}`}
      data-testid="main-content"
    >
      {children}
    </main>
  );
};
