// live-context-ai-chat/frontend/src/api/client.js
import axios from 'axios';

/**
 * Базовый экземпляр HTTP-клиента для связи с FastAPI бэкендом.
 */
const apiClient = axios.create({
  // Базовый префикс для всех REST запросов. 
  // Благодаря настройкам Vite (proxy), '/api' транслируется в 'http://localhost:8000/api'
  baseURL: '/api',
  
  headers: {
    'Content-Type': 'application/json',
    'Accept': 'application/json'
  },
  
  // Таймаут по умолчанию для обычных CRUD операций
  timeout: 30000 
});

// Глобальный перехватчик ответов (опционально)
// Здесь можно добавить логику обработки 401/403 ошибок, 
// но в нашем MVP ошибки обрабатываются напрямую в Pinia-сторах
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    // Выводим системную информацию в консоль для удобной отладки
    console.error('[Axios Error]', error.response?.status, error.response?.data?.detail || error.message);
    return Promise.reject(error);
  }
);

export default apiClient;