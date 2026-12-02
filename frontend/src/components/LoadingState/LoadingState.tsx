import { RefreshCw } from "lucide-react";
import type { LoadingStateProps } from "./LoadingState.types";

export const LoadingState = (props: LoadingStateProps) => {
  const { title = "Carregando...", message } = props;

  return (
    <div
      className="min-h-screen bg-slate-900 flex items-center justify-center"
      data-testid="loading-state"
    >
      <div className="text-center">
        <RefreshCw className="w-12 h-12 text-blue-500 animate-spin mx-auto mb-4" />
        <h2 className="text-xl text-white font-semibold">{title}</h2>
        {message && <p className="text-gray-400 mt-2">{message}</p>}
      </div>
    </div>
  );
};
