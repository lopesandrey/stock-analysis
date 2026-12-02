import { Star } from "lucide-react";
import { CONCEPT_EXPLANATIONS } from "../AnalysisTabs.constants";

type InfoTooltipProps = {
  term: string;
  children: React.ReactNode;
};

export const InfoTooltip = (props: InfoTooltipProps) => {
  const { term, children } = props;

  const explanation = CONCEPT_EXPLANATIONS[term.toUpperCase()];
  if (!explanation) return <>{children}</>;

  return (
    <span className="relative group cursor-help inline-block">
      {children}
      <span className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 px-3 py-2 bg-slate-900 text-gray-200 text-xs rounded-lg shadow-xl opacity-0 group-hover:opacity-100 transition-opacity z-50 w-64 text-center leading-relaxed pointer-events-none border border-slate-700">
        {explanation}
      </span>
    </span>
  );
};

type StarRatingProps = {
  stars: number;
  max?: number;
};

export const StarRating = (props: StarRatingProps) => {
  const { stars, max = 5 } = props;

  return (
    <div className="flex gap-0.5">
      {Array.from({ length: max }).map((_, i) => (
        <Star
          key={i}
          className={`w-4 h-4 ${i < stars ? "text-yellow-400 fill-yellow-400" : "text-gray-600"}`}
        />
      ))}
    </div>
  );
};

type TabButtonProps = {
  active: boolean;
  onClick: () => void;
  icon: React.ReactNode;
  label: string;
  testId: string;
};

export const TabButton = (props: TabButtonProps) => {
  const { active, onClick, icon, label, testId } = props;

  return (
    <button
      onClick={onClick}
      className={`px-4 py-2 rounded-lg transition-colors text-sm font-medium flex items-center gap-2 ${
        active
          ? "bg-purple-600 text-white"
          : "bg-slate-700 text-gray-300 hover:bg-slate-600"
      }`}
      data-testid={testId}
    >
      {icon}
      {label}
    </button>
  );
};
