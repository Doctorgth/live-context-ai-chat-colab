// live-context-ai-chat/frontend/vite.config.js
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { fileURLToPath, URL } from 'node:url'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      // Настраиваем алиас '@' для быстрого и чистого импорта компонентов из папки src/
      '@': fileURLToPath(new URL('./src', import.meta.url))
    }
  },
  server: {
    port: 5173, // Стандартный порт разработки фронтенда
    host: '127.0.0.1',
    proxy: {
      // Проксируем REST API запросы на бэкенд FastAPI (избегаем CORS ошибок во время разработки)
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true
      },
      // Проксируем запросы к статическим картинкам воркспейсов, загруженным в temp_paste
      '/images': {
        target: 'http://localhost:8000',
        changeOrigin: true
      }
    }
  }
})