"use client";

/**
 * Authentication Context
 *
 * ⚠️ DEV ONLY - This system uses direct login without a magic link
 */

import {
  createContext,
  useState,
  useEffect,
  useCallback,
  ReactNode,
} from "react";
import {
  AuthContextType,
  User,
  AUTH_TOKEN_KEY,
  AUTH_USER_KEY,
} from "@/types/auth.types";
import { devLogin, fetchMe } from "@/services/api/authApi";

const initialState: AuthContextType = {
  user: null,
  token: null,
  isAuthenticated: false,
  isLoading: true,
  login: async () => false,
  logout: () => {},
  checkAuth: async () => false,
};

export const AuthContext = createContext<AuthContextType>(initialState);

type AuthProviderProps = {
  children: ReactNode;
};

export const AuthProvider = (props: AuthProviderProps) => {
  const { children } = props;

  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  const isAuthenticated = !!token && !!user;

  /**
   * Saves data to localStorage
   */
  const saveToStorage = useCallback((authToken: string, authUser: User) => {
    localStorage.setItem(AUTH_TOKEN_KEY, authToken);
    localStorage.setItem(AUTH_USER_KEY, JSON.stringify(authUser));
  }, []);

  /**
   * Clears data from localStorage
   */
  const clearStorage = useCallback(() => {
    localStorage.removeItem(AUTH_TOKEN_KEY);
    localStorage.removeItem(AUTH_USER_KEY);
  }, []);

  /**
   * Logs in with userId (dev only)
   */
  const login = useCallback(
    async (userId: string): Promise<boolean> => {
      try {
        setIsLoading(true);

        const response = await devLogin(userId);

        if (response.success && response.data) {
          const { token: authToken, user: authUser } = response.data;

          setToken(authToken);
          setUser(authUser);
          saveToStorage(authToken, authUser);

          return true;
        }

        return false;
      } catch (error) {
        console.error("Erro no login:", error);
        return false;
      } finally {
        setIsLoading(false);
      }
    },
    [saveToStorage],
  );

  /**
   * Faz logout
   */
  const logout = useCallback(() => {
    setToken(null);
    setUser(null);
    clearStorage();
  }, [clearStorage]);

  /**
   * Checks whether the user is authenticated
   */
  const checkAuth = useCallback(async (): Promise<boolean> => {
    try {
      const storedToken = localStorage.getItem(AUTH_TOKEN_KEY);
      const storedUser = localStorage.getItem(AUTH_USER_KEY);

      if (!storedToken || !storedUser) {
        return false;
      }

      // Tries to validate the token with the backend
      const response = await fetchMe(storedToken);

      if (response.success && response.data) {
        setToken(storedToken);
        setUser({
          id: response.data.id,
          email: response.data.email,
          name: response.data.name,
        });
        return true;
      }

      // Invalid token, clears storage
      clearStorage();
      return false;
    } catch (error) {
      console.error("Erro ao verificar autenticação:", error);
      clearStorage();
      return false;
    }
  }, [clearStorage]);

  /**
   * Initializes authentication on load
   */
  useEffect(() => {
    const init = async () => {
      setIsLoading(true);

      try {
        const storedToken = localStorage.getItem(AUTH_TOKEN_KEY);
        const storedUser = localStorage.getItem(AUTH_USER_KEY);

        if (storedToken && storedUser) {
          // Tries to use the storage data first (faster)
          setToken(storedToken);
          setUser(JSON.parse(storedUser));

          // Validates in background
          checkAuth();
        }
      } catch (error) {
        console.error("Erro ao inicializar auth:", error);
        clearStorage();
      } finally {
        setIsLoading(false);
      }
    };

    init();
  }, [checkAuth, clearStorage]);

  const value: AuthContextType = {
    user,
    token,
    isAuthenticated,
    isLoading,
    login,
    logout,
    checkAuth,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};
