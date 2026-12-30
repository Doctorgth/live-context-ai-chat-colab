// live-context-ai-chat/frontend/src/composables/useClipboard.js
import { onMounted, onUnmounted } from 'vue';

/**
 * Композитная функция для перехвата вставки изображений из системного буфера обмена (Ctrl+V / Cmd+V).
 * 
 * @param {Function} onImagePasted - Колбэк, вызываемый при обнаружении картинки. Принимает Array<File>.
 * @param {Object} [targetRef=null] - Ссылка (Vue ref) на DOM-элемент, внутри которого ловится вставка. Если null — слушает глобально на уровне window.
 */
export function useClipboard(onImagePasted, targetRef = null) {
  
  const handlePaste = (event) => {
    const clipboardData = event.clipboardData || window.clipboardData;
    if (!clipboardData) return;

    const items = clipboardData.items;
    if (!items) return;

    const pastedFiles = [];

    for (const item of items) {
      // Нас интересуют только элементы, являющиеся файлами изображений
      if (item.type.indexOf('image') !== -1) {
        const file = item.getAsFile();
        if (file) {
          pastedFiles.push(file);
        }
      }
    }

    // Если в буфере обмена были обнаружены картинки
    if (pastedFiles.length > 0) {
      // Предотвращаем стандартное поведение вставки, 
      // чтобы браузер не пытался вписать бинарную строку в текстовое поле
      event.preventDefault();
      
      // Передаем файлы в колбэк на отправку
      onImagePasted(pastedFiles);
    }
  };

  onMounted(() => {
    // Если передан ref — вешаем слушатель на него, иначе на окно браузера
    const element = targetRef ? targetRef.value : window;
    if (element) {
      element.addEventListener('paste', handlePaste);
    }
  });

  onUnmounted(() => {
    const element = targetRef ? targetRef.value : window;
    if (element) {
      element.removeEventListener('paste', handlePaste);
    }
  });
}