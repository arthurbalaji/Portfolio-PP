/** @type {import('next').NextConfig} */
const nextConfig = {
  output: 'standalone',
  reactStrictMode: true,
  images: {
    domains: ['storage.googleapis.com', 'localhost'],
    unoptimized: true,
  },
}

module.exports = nextConfig
