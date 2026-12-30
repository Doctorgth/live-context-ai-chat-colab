// live-context-ai-chat/frontend/src/composables/useDragDrop.js
import { ref } from 'vue';

/**
 * Композитная функция для удобной обработки Drag & Drop событий файлов.
 * Решает проблему мерцания при перетаскивании над дочерними элементами через счетчик.
 * 
 * @param {Function} onFilesDropped - Колбэк, вызываемый при успешном сбросе файлов. Принимает Array<File>.
 * @returns {Object} - Реактивное состояние перетаскивания и объект слушателей для директивы v-on
 */
export function useDragDrop(onFilesDropped) {
  const isDragging = ref(false);
  let dragCounter = 0;

  /**
   * Проверяет, переносится ли именно файл, а не текст/ссылка
   */
  const containsFiles = (event) => {
    if (event.dataTransfer && event.dataTransfer.types) {
      return Array.from(event.dataTransfer.types).includes('Files');
    }
    return false;
  };

  const handleDragEnter = (e) => {
    e.preventDefault();
    if (!containsFiles(e)) return;

    dragCounter++;
    isDragging.value = true;
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    dragCounter--;

    // Сбрасываем флаг, только если мы вышли за границы самого верхнего родительского контейнера
    if (dragCounter <= 0) {
      isDragging.value = false;
      dragCounter = 0;
    }
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    // Делаем явную индикацию копирования файла при наведении
    if (containsFiles(e)) {
      e.dataTransfer.dropEffect = 'copy';
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    isDragging.value = false;
    dragCounter = 0;

    if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      const filesList = Array.from(e.dataTransfer.files);
      if (onFilesDropped) {
        onFilesDropped(filesList);
      }
    }
  };

  // Пакет обработчиков, который можно легко привязать к любому компоненту через v-on="dragEvents"
  const dragEvents = {
    dragenter: handleDragEnter,
    dragleave: handleDragLeave,
    dragover: handleDragOver,
    drop: handleDrop
  };

  return {
    isDragging,
    dragEvents
  };
}