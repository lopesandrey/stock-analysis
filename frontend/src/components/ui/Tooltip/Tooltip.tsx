/**
 * Tooltip Component - Using Radix UI for accessible tooltips
 */
import * as TooltipPrimitive from "@radix-ui/react-tooltip";
import { Info } from "lucide-react";
import { ReactNode } from "react";

type TooltipProps = {
  content: string;
  children?: ReactNode;
  showIcon?: boolean;
};

export const Tooltip = ({
  content,
  children,
  showIcon = true,
}: TooltipProps) => {
  return (
    <TooltipPrimitive.Provider delayDuration={200}>
      <TooltipPrimitive.Root>
        <TooltipPrimitive.Trigger asChild>
          <span className="inline-flex items-center cursor-help">
            {children}
            {showIcon && (
              <Info className="w-3 h-3 ml-1 text-gray-500 hover:text-gray-300 transition-colors" />
            )}
          </span>
        </TooltipPrimitive.Trigger>
        <TooltipPrimitive.Portal>
          <TooltipPrimitive.Content
            className="z-50 max-w-xs px-3 py-2 text-xs text-white bg-slate-900 rounded-lg shadow-lg border border-slate-700 animate-in fade-in-0 zoom-in-95"
            sideOffset={5}
          >
            {content}
            <TooltipPrimitive.Arrow className="fill-slate-900" />
          </TooltipPrimitive.Content>
        </TooltipPrimitive.Portal>
      </TooltipPrimitive.Root>
    </TooltipPrimitive.Provider>
  );
};
