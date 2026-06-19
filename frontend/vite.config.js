import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Прокси на бэкенд FastAPI, чтобы фронтенд обращался к /api без CORS-проблем.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: { '/api': 'http://localhost:8000' },
  },
})
