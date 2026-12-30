import apiClient from '@/api/client.js';

export async function getModelStatus() {
  const res = await apiClient.get('/models/status');
  return res.data;
}

export async function updateModelConfig(payload) {
  const res = await apiClient.put('/models/config', payload);
  return res.data;
}

export async function downloadModel(url) {
  const res = await apiClient.post('/models/download', { url });
  return res.data;
}

export async function cancelModelDownload() {
  const res = await apiClient.post('/models/download/cancel');
  return res.data;
}

export async function loadModel(modelPath, nCtx = 131072, nGpuLayers = -1, flashAttn = true, cacheType = 'q4_0', autoFitMemory = true) {
  const res = await apiClient.post('/models/load', {
    model_path: modelPath,
    n_ctx: nCtx,
    n_gpu_layers: nGpuLayers,
    flash_attn: flashAttn,
    cache_type: cacheType,
    auto_fit_memory: autoFitMemory
  });
  return res.data;
}

export async function unloadModel() {
  const res = await apiClient.post('/models/unload');
  return res.data;
}
