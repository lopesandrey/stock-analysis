/**
 * Shared types for the HTTP layer
 */

import type { AxiosError, AxiosResponse } from "axios";

/**
 * Standard API error structure
 */
export type ApiErrorData = {
  error?: string;
  message?: string;
  details?: string;
};

/**
 * Typed API error
 */
export type ApiError = AxiosError<ApiErrorData>;

/**
 * Typed API response
 */
export type ApiResponse<T> = AxiosResponse<T>;

/**
 * Custom request configuration
 */
export type RequestConfig = {
  /** Skip automatic token injection */
  skipAuth?: boolean;
  /** Custom timeout in milliseconds */
  timeout?: number;
};
