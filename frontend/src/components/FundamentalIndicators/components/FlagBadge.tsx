/**
 * FlagBadge - Fundamental alert flag badge
 */

import { Tooltip } from "@/components/ui/Tooltip";
import type { FundamentalFlag } from "@/types/fundamental.types";
import { getFlagColorClass } from "@/types/fundamental.types";

type FlagBadgeProps = {
  flag: FundamentalFlag;
};

export const FlagBadge = ({ flag }: FlagBadgeProps) => {
  const colorClass = getFlagColorClass(flag.color);

  return (
    <Tooltip content={flag.description} showIcon={false}>
      <div
        className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full border ${colorClass} cursor-help`}
      >
        <span>{flag.emoji}</span>
        <span className="font-medium text-sm">{flag.name}</span>
      </div>
    </Tooltip>
  );
};
