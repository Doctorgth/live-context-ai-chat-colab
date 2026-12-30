// live-context-ai-chat/frontend/src/api/messages.js
import apiClient from '@/api/client.js';

/**
 * Обновить параметры сообщения на сервере (например, закрепить или изменить текст).
 * 
 * @param {string} workspaceId - UUID воркспейса, к которому относится чат
 * @param {number} messageId - Инкрементный целочисленный ID сообщения в истории
 * @param {Object} payload - Поля для частичного обновления ({ is_important?: boolean, content?: string, images?: Array<string> })
 * @returns {Promise<Object>} - Обновленный объект сообщения с бэкенда
 */
export async function updateMessage(workspaceId, messageId, payload) {
  const response = await apiClient.put(`/workspaces/${workspaceId}/messages/${messageId}`, payload);
  return response.data;
}

/**
 * Физически удалить сообщение из истории переписки воркспейса на сервере.
 * 
 * @param {string} workspaceId - UUID воркспейса
 * @param {number} messageId - Инкрементный целочисленный ID сообщения в истории
 */
export async function deleteMessage(workspaceId, messageId) {
  await apiClient.delete(`/workspaces/${workspaceId}/messages/${messageId}`);
}