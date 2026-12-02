/**
 * HTTP Layer exports
 *
 * Centralizes all exports of the HTTP layer:
 * - axiosClient: for browser use (with auth interceptors)
 * - axiosServer: for server use (Next.js API routes, SSR)
 * - types: tipos compartilhados
 */

export { default as axiosClient } from "./axiosClient";
export { default as axiosServer } from "./axiosServer";
export * from "./types";
