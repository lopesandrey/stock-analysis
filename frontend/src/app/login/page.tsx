"use client";

/**
 * ⚠️ DEV ONLY - Login page for development
 */

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { DevUserSelector } from "@/components/auth";
import { useAuth } from "@/hooks/auth";

export default function LoginPage() {
  const router = useRouter();
  const { isAuthenticated, isLoading } = useAuth();

  // Redirects if already authenticated
  useEffect(() => {
    if (!isLoading && isAuthenticated) {
      router.push("/");
    }
  }, [isAuthenticated, isLoading, router]);

  const handleLoginSuccess = () => {
    router.push("/");
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 to-slate-800 flex items-center justify-center p-4">
      <DevUserSelector onLoginSuccess={handleLoginSuccess} />
    </div>
  );
}
