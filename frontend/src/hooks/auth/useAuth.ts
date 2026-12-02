"use client";

/**
 * Hook to access the authentication context
 *
 * ⚠️ DEV ONLY - Dev login system
 */

import { useContext } from "react";
import { AuthContext } from "@/contexts/auth";
import { AuthContextType } from "@/types/auth.types";

export const useAuth = (): AuthContextType => {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error("useAuth deve ser usado dentro de um AuthProvider");
  }

  return context;
};
