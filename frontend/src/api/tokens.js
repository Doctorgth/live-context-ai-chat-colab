// live-context-ai-chat/frontend/src/api/tokens.js
import apiClient from '@/api/client.js';

/**
 * Запрашивает точный расчет токенов всего контекста (файлы + история + ввод) у бэкенда.
 *
 * @param {string} workspaceId - UUID активного проекта
 * @param {string} message - Текущий текст в поле ввода
 * @param {Array<string>} images - Список путей к прикрепленным изображениям
 * @returns {Promise<Object>} - Объект с общим кол-вом токенов и детализацией по частям
 */
export async function fetchTokenCount(workspaceId, message, images = []) {
  const response = await apiClient.post('/tokens/count', {
    workspace_id: workspaceId,
    message: message,
    images: images
  });

  // Возвращает структуру вида: { total_tokens: number, parts: { ... } }
  return response.data;
}