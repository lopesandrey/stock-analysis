/**
 * Axios Server Instance
 *
 * Instance configured for server-side use (Next.js API routes, Server Components).
 * Differs from the client:
 * - Base URL points directly to the backend (bypassing the proxy)
 * - Does not include authentication interceptors (tokens are passed manually)
 * - No redirect handling (window does not exist on the server)
 */

import axios from "axios";

const BACKEND_URL = process.env.BACKEND_URL || "http://localhost:9000";

/**
 * Default timeout of 30 seconds for requests
 */
const DEFAULT_TIMEOUT = 30000;

/**
 * Axios instance configured for server-side use
 */
const axiosServer = axios.create({
  baseURL: BACKEND_URL,
  timeout: DEFAULT_TIMEOUT,
  headers: {
    "Content-Type": "application/json",
  },
});

export default axiosServer;
