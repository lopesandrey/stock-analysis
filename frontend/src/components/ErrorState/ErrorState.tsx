import { AlertCircle } from "lucide-react";
import type { ErrorStateProps } from "./ErrorState.types";

export const ErrorState = (props: ErrorStateProps) => {
  const { title = "Erro ao carregar dados", message, onRetry } = props;

  return (
    <div
      className="min-h-screen bg-slate-900 flex items-center justify-center"
      data-testid="error-state"
    >
      <div className="text-center max-w-md">
        <AlertCircle className="w-12 h-12 text-red-500 mx-auto mb-4" />
        <h2 className="text-xl text-white font-semibold">{title}</h2>
        {message && <p className="text-gray-400 mt-2 mb-4">{message}</p>}
        {onRetry && (
          <button
            onClick={onRetry}
            className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
            data-testid="retry-button"
          >
            Tentar novamente
          </button>
        )}
      </div>
    </div>
  );
};
