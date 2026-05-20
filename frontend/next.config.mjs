/** @type {import('next').NextConfig} */
const backendUrl = process.env.BACKEND_URL || "http://127.0.0.1:5000";

const proxyPaths = [
  "api",
  "upload",
  "save-application",
  "save-document",
  "documents",
  "document",
  "logout",
  "profile",
  "hod",
  "lecturer",
  "companies",
  "company",
];

const rewrites = proxyPaths.flatMap((segment) => [
  { source: `/${segment}`, destination: `${backendUrl}/${segment}` },
  { source: `/${segment}/:path*`, destination: `${backendUrl}/${segment}/:path*` },
]);

const nextConfig = {
  async rewrites() {
    return rewrites;
  },
};

export default nextConfig;
