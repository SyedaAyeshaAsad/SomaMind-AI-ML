import react from '@vitejs/plugin-react'
import { defineConfig, loadEnv } from 'vite'

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '')
  const proxy = {
    '/api/project1': {
      target: env.PROJECT1_API_PROXY_TARGET || 'http://127.0.0.1:8000',
      changeOrigin: true,
      rewrite: path => path.replace(/^\/api\/project1(?=\/|$)/, ''),
    },
    '/api/project2': {
      target: env.PROJECT2_API_PROXY_TARGET || 'http://127.0.0.1:8001',
      changeOrigin: true,
    },
  }
  return {
    plugins: [react()],
    server: { host: '127.0.0.1', port: 5174, strictPort: true, proxy },
    preview: { host: '127.0.0.1', port: 4174, strictPort: true, proxy },
  }
})
