// live-context-ai-chat/frontend/src/composables/useResponseTimer.js
import { ref, onUnmounted } from 'vue';

/**
 * Композитная функция для отслеживания времени ожидания ответа от модели.
 * Измеряет время с субсекундной точностью (один знак после запятой).
 */
export function useResponseTimer() {
  const seconds = ref(0);
  let intervalId = null;
  let startTime = 0;

  /**
   * Запускает таймер ожидания
   */
  const startTimer = () => {
    stopTimer(); // Предотвращаем размножение таймеров при повторных вызовах
    seconds.value = 0.0;
    startTime = Date.now();

    intervalId = setInterval(() => {
      const elapsedMs = Date.now() - startTime;
      // Преобразуем миллисекунды в секунды с точностью до 1 знака
      seconds.value = parseFloat((elapsedMs / 1000).toFixed(1));
    }, 100); // Обновление каждые 100мс для плавной анимации субсекунд
  };

  /**
   * Останавливает таймер, фиксируя итоговое значение времени ожидания
   */
  const stopTimer = () => {
    if (intervalId) {
      clearInterval(intervalId);
      intervalId = null;
    }
  };

  /**
   * Полностью сбрасывает показания счетчика
   */
  const resetTimer = () => {
    stopTimer();
    seconds.value = 0.0;
  };

  // Гарантируем очистку интервала при уничтожении компонента для избежания утечек памяти
  onUnmounted(() => {
    stopTimer();
  });

  return {
    seconds,
    startTimer,
    stopTimer,
    resetTimer
  };
}