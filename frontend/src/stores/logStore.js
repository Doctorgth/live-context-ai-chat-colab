// live-context-ai-chat/frontend/src/stores/logStore.js
import { defineStore } from 'pinia';
import { ref } from 'vue';
import apiClient from '@/api/client.js';

export const useLogStore = defineStore('log', () => {
  // --- Состояние (State) ---
  const logs = ref([]);
  const isLoading = ref(false);

  // --- Действия (Actions) ---

  /**
   * Загружает накопленный лог ошибок с бэкенда (из файла logs.json)
   */
  async function fetchLogs() {
    isLoading.value = true;
    try {
      const response = await apiClient.get('/logs');
      // Бэкенд возвращает словарь {"logs": ["...", "..."]}
      logs.value = response.data.logs || [];
    } catch (err) {
      console.warn('[LogStore] Сервер недоступен, загрузка логов не удалась:', err);
      // Логируем локально в массив интерфейса
      addLocalError(`Не удалось синхронизировать логи с сервером: ${err.message}`);
    } finally {
      isLoading.value = false;
    }
  }

  /**
   * Добавить локальную ошибку фронтенда (сетевые ошибки, ошибки парсинга и т.д.)
   * @param {string} message - Текст ошибки
   */
  function addError(message) {
    const timestamp = new Date().toLocaleTimeString('ru-RU', {
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
      hour12: false
    });
    const formattedMsg = `[${timestamp}] ${message}`;
    logs.value.unshift(formattedMsg); // Добавляем в начало (самые новые — сверху)
  }

  /**
   * Служебное добавление лога с уже готовым форматированием
   */
  function addLocalError(formattedMsg) {
    logs.value.unshift(formattedMsg);
  }

  /**
   * Полная очистка логов на бэкенде и на фронтенде
   */
  async function clearLogs() {
    try {
      await apiClient.delete('/logs');
      logs.value = [];
    } catch (err) {
      console.error('[LogStore] Ошибка очистки логов на сервере:', err);
      addError(`Не удалось очистить лог на сервере: ${err.message}`);
    }
  }

  return {
    logs,
    isLoading,
    fetchLogs,
    addError,
    clearLogs
  };
});