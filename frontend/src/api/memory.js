import apiClient from '@/api/client.js';

export async function getMemoryState(workspaceId) {
  const res = await apiClient.get(`/workspaces/${workspaceId}/memory`);
  return res.data;
}

export async function setGlobalGoal(workspaceId, globalGoal) {
  const res = await apiClient.put(`/workspaces/${workspaceId}/memory/goal`, {
    global_goal: globalGoal
  });
  return res.data;
}

export async function addMemoryItem(workspaceId, content) {
  const res = await apiClient.post(`/workspaces/${workspaceId}/memory`, { content });
  return res.data;
}

export async function updateMemoryItem(workspaceId, memoryId, content) {
  const res = await apiClient.put(`/workspaces/${workspaceId}/memory/${memoryId}`, { content });
  return res.data;
}

export async function deleteMemoryItem(workspaceId, memoryId) {
  await apiClient.delete(`/workspaces/${workspaceId}/memory/${memoryId}`);
}

export async function clearAllMemory(workspaceId) {
  await apiClient.delete(`/workspaces/${workspaceId}/memory`);
}
