/**
 * IndicatorRow - Indicator row with explanatory tooltip
 */

import { HelpCircle, CheckCircle, XCircle } from "lucide-react";
import { Tooltip } from "@/components/ui/Tooltip";
import { formatTooltipContent } from "../FundamentalIndicators.constants";

type IndicatorRowProps = {
  label: string;
  value: string;
  helpKey: string;
  isPositive?: boolean;
  isNegative?: boolean;
};

export const IndicatorRow = ({
  label,
  value,
  helpKey,
  isPositive,
  isNegative,
}: IndicatorRowProps) => {
  return (
    <div className="flex items-center justify-between py-2 border-b border-gray-700/50 last:border-0">
      <div className="flex items-center gap-2">
        <Tooltip content={formatTooltipContent(helpKey)} showIcon={false}>
          <span className="text-gray-300 text-sm cursor-help hover:text-white transition-colors">
            {label}
          </span>
        </Tooltip>
        <HelpCircle className="w-3.5 h-3.5 text-gray-500" />
      </div>
      <div className="flex items-center gap-2">
        <span
          className={`font-mono font-semibold ${
            isPositive
              ? "text-green-400"
              : isNegative
                ? "text-red-400"
                : "text-white"
          }`}
        >
          {value}
        </span>
        {isPositive && <CheckCircle className="w-4 h-4 text-green-400" />}
        {isNegative && <XCircle className="w-4 h-4 text-red-400" />}
      </div>
    </div>
  );
};
