import { defineConfig } from 'vite'

export default defineConfig({
  // During development the API runs on port 8000
  server: { proxy: { '/api': 'http://127.0.0.1:8000' } },
})
