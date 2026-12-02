/**
 * Response Interceptor
 *
 * Handles errors centrally:
 * - 401: Removes token and redirects to login
 * - Others: Extracts the error message from the API
 */

import type { AxiosInstance, AxiosError, AxiosResponse } from "axios";
import { AUTH_TOKEN_KEY } from "@/types/auth.types";
import type { ApiErrorData } from "../types";

/**
 * Extracts the error message from the API response
 */
const extractErrorMessage = (error: AxiosError<ApiErrorData>): string => {
  // Network error (no response)
  if (!error.response) {
    if (error.code === "ECONNABORTED") {
      return "Tempo limite da requisição excedido";
    }
    return "Erro de conexão com o servidor";
  }

  // Tries to extract the message from the response
  const data = error.response.data;

  if (data) {
    if (typeof data.error === "string") {
      return data.error;
    }
    if (typeof data.message === "string") {
      return data.message;
    }
  }

  // Fallback to HTTP status
  const statusMessages: Record<number, string> = {
    400: "Requisição inválida",
    401: "Sessão expirada. Faça login novamente.",
    403: "Acesso negado",
    404: "Recurso não encontrado",
    500: "Erro interno do servidor",
    502: "Servidor indisponível",
    503: "Serviço temporariamente indisponível",
  };

  return (
    statusMessages[error.response.status] ||
    `Erro: ${error.response.status} ${error.response.statusText}`
  );
};

/**
 * Configures the response interceptor on the axios instance
 */
export const setupResponseInterceptor = (instance: AxiosInstance): void => {
  instance.interceptors.response.use(
    (response: AxiosResponse) => response,
    (error: AxiosError<ApiErrorData>) => {
      // 401 - Session expired: removes token and redirects
      if (error.response?.status === 401) {
        if (typeof window !== "undefined") {
          localStorage.removeItem(AUTH_TOKEN_KEY);
          // Only redirect if not already on the login page
          if (!window.location.pathname.includes("/login")) {
            window.location.href = "/login";
          }
        }
      }

      // Extracts the message and rejects with a standardized Error
      const message = extractErrorMessage(error);
      return Promise.reject(new Error(message));
    },
  );
};
