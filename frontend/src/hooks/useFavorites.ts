"use client";

import { createContext, useContext, useState, useEffect, useCallback, type ReactNode } from "react";
import React from "react";

const STORAGE_KEY = "b3-favorite-stocks";

type FavoritesContextValue = {
  favorites: string[];
  toggle: (ticker: string) => void;
  remove: (ticker: string) => void;
  isFavorite: (ticker: string) => boolean;
};

const FavoritesContext = createContext<FavoritesContextValue | null>(null);

function readFavorites(): string[] {
  if (typeof window === "undefined") return [];
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    return raw ? JSON.parse(raw) : [];
  } catch {
    return [];
  }
}

type FavoritesProviderProps = {
  children: ReactNode;
};

export function FavoritesProvider({ children }: FavoritesProviderProps) {
  const [favorites, setFavorites] = useState<string[]>(() => readFavorites());

  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(favorites));
  }, [favorites]);

  const isFavorite = useCallback(
    (ticker: string) => favorites.includes(ticker),
    [favorites],
  );

  const toggle = useCallback((ticker: string) => {
    setFavorites((prev) =>
      prev.includes(ticker) ? prev.filter((t) => t !== ticker) : [...prev, ticker],
    );
  }, []);

  const remove = useCallback((ticker: string) => {
    setFavorites((prev) => prev.filter((t) => t !== ticker));
  }, []);

  return React.createElement(
    FavoritesContext.Provider,
    { value: { favorites, toggle, remove, isFavorite } },
    children,
  );
}

export function useFavorites(): FavoritesContextValue {
  const ctx = useContext(FavoritesContext);
  if (!ctx) {
    throw new Error("useFavorites must be used within a FavoritesProvider");
  }
  return ctx;
}
