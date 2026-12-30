// live-context-ai-chat/frontend/src/api/workspaces.js
import apiClient from '@/api/client.js';

/**
 * Запросить у бэкенда список всех существующих воркспейсов.
 * 
 * @returns {Promise<Array>} - Массив конфигураций воркспейсов
 */
export async function getWorkspaces() {
  const response = await apiClient.get('/workspaces');
  return response.data;
}

/**
 * Получить детальные данные и историю сообщений по конкретному воркспейсу.
 * 
 * @param {string} id - UUID воркспейса
 * @returns {Promise<Object>} - Данные воркспейса
 */
export async function getWorkspace(id) {
  const response = await apiClient.get(`/workspaces/${id}`);
  return response.data;
}

/**
 * Отправить запрос на создание нового воркспейса (или клонирование существующего).
 * 
 * @param {Object} payload - Тело запроса ({ name: string, base_workspace_id?: string })
 * @returns {Promise<Object>} - Созданный воркспейс
 */
export async function createWorkspace(payload) {
  const response = await apiClient.post('/workspaces', payload);
  return response.data;
}

/**
 * Обновить параметры воркспейса на сервере.
 * 
 * @param {string} id - UUID воркспейса
 * @param {Object} payload - Измененные поля настроек
 * @returns {Promise<Object>} - Обновленный воркспейс
 */
export async function updateWorkspace(id, payload) {
  const response = await apiClient.put(`/workspaces/${id}`, payload);
  return response.data;
}

/**
 * Удалить воркспейс на сервере.
 * 
 * @param {string} id - UUID удаляемого воркспейса
 */
export async function deleteWorkspace(id) {
  await apiClient.delete(`/workspaces/${id}`);
}