/**
 * PromptSection - Displays the AI prompt for Claude Desktop
 */
import { Copy, CheckCircle } from "lucide-react";

type PromptSectionProps = {
  prompt: string;
  showPrompt: boolean;
  copied: boolean;
  onToggleShowPrompt: () => void;
  onCopyPrompt: () => void;
};

export const PromptSection = (props: PromptSectionProps) => {
  const { prompt, showPrompt, copied, onToggleShowPrompt, onCopyPrompt } =
    props;

  if (!prompt) {
    return null;
  }

  return (
    <div className="bg-slate-800/50 rounded-lg p-4">
      <div className="flex items-center justify-between mb-2">
        <p className="text-gray-400 text-sm">Prompt para Claude Desktop:</p>
        <div className="flex gap-2">
          <button
            onClick={onToggleShowPrompt}
            className="text-purple-400 text-sm hover:text-purple-300"
          >
            {showPrompt ? "Ocultar" : "Mostrar"} Prompt
          </button>
          <button
            onClick={onCopyPrompt}
            className="flex items-center gap-1 text-purple-400 text-sm hover:text-purple-300"
          >
            {copied ? (
              <CheckCircle className="w-4 h-4" />
            ) : (
              <Copy className="w-4 h-4" />
            )}
            {copied ? "Copiado!" : "Copiar"}
          </button>
        </div>
      </div>
      {showPrompt && (
        <pre className="bg-slate-900 rounded-lg p-3 text-xs text-gray-300 overflow-x-auto max-h-64 overflow-y-auto">
          {prompt}
        </pre>
      )}
    </div>
  );
};
