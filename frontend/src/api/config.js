import apiClient from '@/api/client.js';

export async function getPromptsConfig() {
  const res = await apiClient.get('/config/prompts');
  return res.data;
}

export async function updatePromptsConfig(payload) {
  const res = await apiClient.put('/config/prompts', payload);
  return res.data;
}

export async function resetPromptsConfig() {
  const res = await apiClient.post('/config/prompts/reset');
  return res.data;
}

export async function getSystemPromptPresets() {
  const res = await apiClient.get('/config/system-prompts');
  return res.data;
}

export async function createSystemPromptPreset(name, content) {
  const res = await apiClient.post('/config/system-prompts', { name, content });
  return res.data;
}

export async function updateSystemPromptPreset(presetId, payload) {
  const res = await apiClient.put(`/config/system-prompts/${presetId}`, payload);
  return res.data;
}

export async function deleteSystemPromptPreset(presetId) {
  const res = await apiClient.delete(`/config/system-prompts/${presetId}`);
  return res.data;
}
