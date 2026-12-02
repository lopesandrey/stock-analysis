/**
 * Request Interceptor
 *
 * Automatically adds the JWT token to all client requests
 */

import type { AxiosInstance, InternalAxiosRequestConfig } from "axios";
import { AUTH_TOKEN_KEY } from "@/types/auth.types";

/**
 * Configures the request interceptor on the axios instance
 */
export const setupRequestInterceptor = (instance: AxiosInstance): void => {
  instance.interceptors.request.use(
    (config: InternalAxiosRequestConfig) => {
      // Only adds the token if running in the browser
      if (typeof window !== "undefined") {
        const token = localStorage.getItem(AUTH_TOKEN_KEY);

        if (token && config.headers) {
          config.headers.Authorization = `Bearer ${token}`;
        }
      }

      return config;
    },
    (error) => {
      return Promise.reject(error);
    },
  );
};
