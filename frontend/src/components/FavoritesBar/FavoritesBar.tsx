"use client";

import Link from "next/link";
import { X } from "lucide-react";
import { useFavorites } from "@/hooks/useFavorites";
import { CollapsibleSection } from "@/components/CollapsibleSection";

export const FavoritesBar = () => {
  const { favorites, remove } = useFavorites();

  if (favorites.length === 0) return null;

  return (
    <div className="mb-6">
      <CollapsibleSection title="Favoritos" count={favorites.length}>
        <div className="flex flex-wrap gap-2 pt-4">
          {favorites.map((ticker) => (
            <div
              key={ticker}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 bg-amber-500/10 border border-amber-500/30 text-amber-400 rounded-lg text-sm font-medium"
            >
              <Link
                href={`/analysis/${ticker}`}
                className="hover:text-amber-300 transition-colors"
              >
                {ticker}
              </Link>
              <button
                type="button"
                onClick={() => remove(ticker)}
                className="p-0.5 hover:bg-amber-500/20 rounded transition-colors"
                aria-label={`Remover ${ticker} dos favoritos`}
              >
                <X className="w-3 h-3" />
              </button>
            </div>
          ))}
        </div>
      </CollapsibleSection>
    </div>
  );
};
