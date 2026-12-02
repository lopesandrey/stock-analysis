/** @type {import('next').NextConfig} */
const nextConfig = {
  output: "standalone",
  // Note: Rewrites are NOT used because they're evaluated at build time.
  // Instead, we use API routes (src/app/api/[...path]/route.ts) for proxying
  // to the backend, which reads BACKEND_URL at runtime.
};

module.exports = nextConfig;
