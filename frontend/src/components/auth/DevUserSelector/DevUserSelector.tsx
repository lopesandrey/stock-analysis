"use client";

/**
 * ⚠️ DEV ONLY - User selector for development
 *
 * This component lets you select a user from the list to
 * log in directly without a magic link.
 */

import { useState, useEffect } from "react";
import {
  User,
  AlertTriangle,
  LogIn,
  Loader2,
  ChevronDown,
  Check,
} from "lucide-react";
import * as Select from "@radix-ui/react-select";
import { useAuth } from "@/hooks/auth";
import { fetchDevUsers } from "@/services/api/authApi";
import type { User as UserType } from "@/types/auth.types";

type DevUserSelectorProps = {
  onLoginSuccess?: () => void;
};

export const DevUserSelector = (props: DevUserSelectorProps) => {
  const { onLoginSuccess } = props;

  const { login, isLoading: isAuthLoading } = useAuth();

  const [users, setUsers] = useState<UserType[]>([]);
  const [selectedUserId, setSelectedUserId] = useState<string>("");
  const [isLoadingUsers, setIsLoadingUsers] = useState(true);
  const [isLoggingIn, setIsLoggingIn] = useState(false);
  const [error, setError] = useState<string | null>(null);

  /**
   * Loads the list of users
   */
  useEffect(() => {
    const loadUsers = async () => {
      try {
        setIsLoadingUsers(true);
        const response = await fetchDevUsers();

        if (response.success) {
          setUsers(response.data);
        } else {
          setError("Erro ao carregar usuários");
        }
      } catch (err) {
        console.error("Erro ao carregar usuários:", err);
        setError("Não foi possível conectar ao servidor");
      } finally {
        setIsLoadingUsers(false);
      }
    };

    loadUsers();
  }, []);

  /**
   * Logs in with the selected user
   */
  const handleLogin = async () => {
    if (!selectedUserId) {
      setError("Selecione um usuário");
      return;
    }

    try {
      setIsLoggingIn(true);
      setError(null);

      const success = await login(selectedUserId);

      if (success) {
        onLoginSuccess?.();
      } else {
        setError("Falha ao fazer login");
      }
    } catch (err) {
      console.error("Erro no login:", err);
      setError("Erro inesperado ao fazer login");
    } finally {
      setIsLoggingIn(false);
    }
  };

  const handleValueChange = (value: string) => {
    setSelectedUserId(value);
    setError(null);
  };

  const isLoading = isLoadingUsers || isAuthLoading || isLoggingIn;

  const selectedUser = users.find((u) => u.id === selectedUserId);

  return (
    <div className="bg-slate-800 rounded-lg p-6 max-w-md w-full shadow-xl border border-slate-700">
      {/* Header */}
      <div className="text-center mb-6">
        <div className="w-16 h-16 bg-blue-500/20 rounded-full flex items-center justify-center mx-auto mb-4">
          <User className="w-8 h-8 text-blue-400" />
        </div>
        <h2 className="text-xl font-bold text-white">B3 Stock Analysis</h2>
        <p className="text-slate-400 text-sm">Login de Desenvolvimento</p>
      </div>

      {/* Warning */}
      <div className="bg-amber-500/10 border border-amber-500/20 rounded-lg p-3 mb-4 flex items-start gap-3">
        <AlertTriangle className="w-5 h-5 text-amber-400 flex-shrink-0 mt-0.5" />
        <div>
          <p className="text-amber-400 font-medium text-sm">
            Modo Desenvolvimento
          </p>
          <p className="text-amber-400/70 text-xs">
            Este login direto será removido em produção.
          </p>
        </div>
      </div>

      {/* Form */}
      <div className="space-y-4">
        {isLoadingUsers ? (
          <div className="flex flex-col items-center justify-center py-8">
            <Loader2 className="w-8 h-8 text-blue-400 animate-spin mb-2" />
            <p className="text-slate-400 text-sm">Carregando usuários...</p>
          </div>
        ) : (
          <>
            {/* Radix Select */}
            <div>
              <label
                htmlFor="user-select"
                className="block text-sm font-medium text-slate-300 mb-2"
              >
                Selecione um usuário
              </label>
              <Select.Root
                value={selectedUserId}
                onValueChange={handleValueChange}
                disabled={isLoading}
              >
                <Select.Trigger
                  id="user-select"
                  className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-3 text-white 
                           focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent
                           disabled:opacity-50 disabled:cursor-not-allowed
                           flex items-center justify-between"
                  aria-label="Selecione um usuário"
                >
                  <Select.Value placeholder="-- Selecione --">
                    {selectedUser ? (
                      <span>
                        {selectedUser.email}{" "}
                        {selectedUser.name ? `(${selectedUser.name})` : ""}
                      </span>
                    ) : (
                      "-- Selecione --"
                    )}
                  </Select.Value>
                  <Select.Icon>
                    <ChevronDown className="w-5 h-5 text-slate-400" />
                  </Select.Icon>
                </Select.Trigger>

                <Select.Portal>
                  <Select.Content
                    className="bg-slate-700 border border-slate-600 rounded-lg shadow-xl overflow-hidden z-50"
                    position="popper"
                    sideOffset={4}
                  >
                    <Select.Viewport className="p-1">
                      {users.map((user) => (
                        <Select.Item
                          key={user.id}
                          value={user.id}
                          className="relative flex items-center px-8 py-2.5 text-white rounded-md 
                                   cursor-pointer select-none outline-none
                                   data-[highlighted]:bg-blue-600 data-[highlighted]:text-white
                                   data-[disabled]:opacity-50 data-[disabled]:pointer-events-none"
                        >
                          <Select.ItemIndicator className="absolute left-2 inline-flex items-center">
                            <Check className="w-4 h-4" />
                          </Select.ItemIndicator>
                          <Select.ItemText>
                            {user.email} {user.name ? `(${user.name})` : ""}
                          </Select.ItemText>
                        </Select.Item>
                      ))}
                    </Select.Viewport>
                  </Select.Content>
                </Select.Portal>
              </Select.Root>
            </div>

            {/* Error */}
            {error && (
              <div className="bg-red-500/10 border border-red-500/20 rounded-lg p-3 text-red-400 text-sm">
                {error}
              </div>
            )}

            {/* Button */}
            <button
              onClick={handleLogin}
              disabled={!selectedUserId || isLoading}
              className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-slate-600 
                       disabled:cursor-not-allowed text-white font-medium py-3 px-4 rounded-lg
                       transition-colors flex items-center justify-center gap-2"
            >
              {isLoggingIn ? (
                <>
                  <Loader2 className="w-5 h-5 animate-spin" />
                  Entrando...
                </>
              ) : (
                <>
                  <LogIn className="w-5 h-5" />
                  Entrar
                </>
              )}
            </button>

            {/* Empty state */}
            {users.length === 0 && !isLoadingUsers && (
              <div className="bg-blue-500/10 border border-blue-500/20 rounded-lg p-3 text-blue-400 text-sm">
                <p className="font-medium">Nenhum usuário cadastrado</p>
                <p className="text-blue-400/70 text-xs mt-1">
                  Use a API /api/auth/dev/create-test-user para criar um usuário
                  de teste.
                </p>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
};
