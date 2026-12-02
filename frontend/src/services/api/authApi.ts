/**
 * Auth API Client
 *
 * Authentication endpoints.
 * ⚠️ DEV ONLY - The /dev/ routes will be removed in production.
 *
 * Note: This file uses axiosClient, but some functions
 * passam token manualmente (ex: fetchMe, logout) porque
 * are called before/after the token is in localStorage.
 */

import axios from "axios";
import type {
  DevUsersResponse,
  DevLoginResponse,
  MeResponse,
} from "@/types/auth.types";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "/api";

/**
 * Axios instance without interceptors for auth
 * Needed because some auth routes are called
 * before the token is available in localStorage
 */
const authAxios = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    "Content-Type": "application/json",
  },
});

/**
 * Lists all users (dev only)
 */
export const fetchDevUsers = async (): Promise<DevUsersResponse> => {
  const { data } = await authAxios.get<DevUsersResponse>("/auth/dev/users");
  return data;
};

/**
 * Logs in with userId (dev only)
 */
export const devLogin = async (userId: string): Promise<DevLoginResponse> => {
  const { data } = await authAxios.post<DevLoginResponse>("/auth/dev/login", {
    userId,
  });
  return data;
};

/**
 * Fetches the authenticated user's data
 * Token is passed manually because it may be called
 * before being saved to localStorage
 */
export const fetchMe = async (token: string): Promise<MeResponse> => {
  const { data } = await authAxios.get<MeResponse>("/auth/me", {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  });
  return data;
};

/**
 * Faz logout
 * Token is passed manually because we need the token
 * that will be removed from localStorage after logout
 */
export const logout = async (token: string): Promise<{ success: boolean }> => {
  const { data } = await authAxios.post<{ success: boolean }>(
    "/auth/logout",
    {},
    {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    },
  );
  return data;
};

export const authApi = {
  fetchDevUsers,
  devLogin,
  fetchMe,
  logout,
};

export default authApi;
