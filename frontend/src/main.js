// live-context-ai-chat/frontend/src/main.js
import { createApp } from 'vue';
import { createPinia } from 'pinia';

// Главный компонент приложения
import App from './App.vue';

// Глобальные стили (Tailwind + кастомные настройки)
import './assets/main.css';

// Стили для подсветки синтаксиса кода теперь управляются через assets/main.css

/**
 * Инициализация приложения
 */
const app = createApp(App);
const pinia = createPinia();

// Подключаем сторы (Pinia)
app.use(pinia);

// Монтируем приложение в index.html
app.mount('#app');

// Логируем успешный запуск в консоль (полезно при отладке в WebView)
console.log('%c Live Context AI Chat %c',
    'background: #f38ba8; color: #11111b; font-weight: bold; border-radius: 3px;',
    'background: transparent;'
);