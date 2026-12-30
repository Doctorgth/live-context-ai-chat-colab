// live-context-ai-chat/frontend/src/api/files.js
import apiClient from '@/api/client.js';

/**
 * Асинхронно отправляет файлы изображений на бэкенд для временного сохранения.
 * Принимает сырые объекты File из DOM-инпутов, буфера обмена или Drag & Drop.
 * 
 * @param {string} workspaceId - UUID активного проекта
 * @param {Array<File>} files - Массив загружаемых файлов изображений (PNG, JPG, WEBP и др.)
 * @returns {Promise<Array<string>>} - Массив относительных путей (/images/{ws_id}/{filename}) для вставки в ChatStreamRequest
 */
export async function uploadImages(workspaceId, files) {
  if (!files || files.length === 0) return [];

  const formData = new FormData();
  
  // Добавляем каждый файл под ключом 'files' (FastAPI ожидает List[UploadFile] с этим именем параметра)
  for (const file of files) {
    formData.append('files', file);
  }

  const response = await apiClient.post(`/files/upload/${workspaceId}`, formData, {
    headers: {
      // Явно указываем тип кодирования формы для передачи бинарных данных
      'Content-Type': 'multipart/form-data'
    }
  });

  // Возвращаем извлеченный из ответа массив путей сохраненных файлов
  return response.data.uploaded_files || [];
}



export async function fetchDirectory(path) {
  const response = await apiClient.get('/files/ls', {
    params: { path }
  });
  return response.data; // { current_path: "...", items: [...] }
}