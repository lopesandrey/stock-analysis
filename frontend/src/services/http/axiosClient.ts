/**
 * Axios Client Instance
 *
 * Instance configured for browser use (client-side).
 * Includes interceptors for:
 * - Adicionar token JWT automaticamente
 * - Handling errors centrally (401, timeouts, etc.)
 */

import axios from "axios";
import {
  setupRequestInterceptor,
  setupResponseInterceptor,
} from "./interceptors";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "/api";

/**
 * Default timeout of 30 seconds for requests
 * Can be overridden per individual request
 */
const DEFAULT_TIMEOUT = 30000;

/**
 * Axios instance configured for client-side use
 */
const axiosClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: DEFAULT_TIMEOUT,
  headers: {
    "Content-Type": "application/json",
  },
});

// Configura interceptors
setupRequestInterceptor(axiosClient);
setupResponseInterceptor(axiosClient);

export default axiosClient;
