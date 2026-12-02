"use client";

/**
 * ⚠️ DEV ONLY - Authentication guard
 *
 * Redirects to /login if not authenticated.
 */

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { Loader2 } from "lucide-react";
import { useAuth } from "@/hooks/auth";

type AuthGuardProps = {
  children: React.ReactNode;
};

export const AuthGuard = (props: AuthGuardProps) => {
  const { children } = props;

  const router = useRouter();
  const { isAuthenticated, isLoading } = useAuth();

  useEffect(() => {
    if (!isLoading && !isAuthenticated) {
      router.push("/login");
    }
  }, [isAuthenticated, isLoading, router]);

  // Shows loading while checking authentication
  if (isLoading) {
    return (
      <div className="flex flex-col items-center justify-center min-h-screen bg-slate-900">
        <Loader2 className="w-10 h-10 text-blue-400 animate-spin mb-4" />
        <p className="text-slate-400">Verificando autenticação...</p>
      </div>
    );
  }

  // If not authenticated, renders nothing (will redirect)
  if (!isAuthenticated) {
    return (
      <div className="flex flex-col items-center justify-center min-h-screen bg-slate-900">
        <Loader2 className="w-10 h-10 text-blue-400 animate-spin mb-4" />
        <p className="text-slate-400">Redirecionando...</p>
      </div>
    );
  }

  // Authenticated, renders the content
  return <>{children}</>;
};
