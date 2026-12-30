<!-- live-context-ai-chat/frontend/src/components/chat/LoaderIndicator.vue -->
<template>
  <div class="flex items-start gap-4 p-4 rounded-xl bg-surface/20 border border-borderLine/30 mr-12 animate-in fade-in slide-in-from-left-2 duration-300">
    <!-- Иконка ассистента с анимацией вращения/пульсации -->
    <div class="flex-shrink-0 w-8 h-8 rounded-lg bg-accent/10 flex items-center justify-center border border-accent/20">
      <Loader2 class="w-5 h-5 text-accent animate-spin" />
    </div>

    <div class="flex flex-col gap-1">
      <!-- Статус-текст -->
      <div class="flex items-center gap-2">
        <span class="text-sm font-semibold text-accent/90">{{ localeStore.t('chat.thinking') }}</span>
        <!-- Декоративные прыгающие точки -->
        <span class="flex gap-1">
          <span class="w-1 h-1 rounded-full bg-accent animate-bounce [animation-delay:-0.3s]"></span>
          <span class="w-1 h-1 rounded-full bg-accent animate-bounce [animation-delay:-0.15s]"></span>
          <span class="w-1 h-1 rounded-full bg-accent animate-bounce"></span>
        </span>
      </div>

      <!-- Динамический счетчик времени из ТЗ -->
      <div class="flex items-center gap-1.5 text-xs text-subtext/60 font-mono">
        <Clock class="w-3 h-3" />
        <span>{{ localeStore.t('chat.waiting') }}</span>
        <span class="text-accent/70 tabular-nums">{{ seconds.toFixed(1) }} {{ localeStore.t('chat.seconds') }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, onUnmounted } from 'vue';
import { Loader2, Clock } from 'lucide-vue-next';
import { useResponseTimer } from '@/composables/useResponseTimer.js';
import { useLocaleStore } from '@/stores/localeStore.js';

const localeStore = useLocaleStore();

// Подключаем наш точный таймер
const { seconds, startTimer, stopTimer } = useResponseTimer();

onMounted(() => {
  // Запускаем отсчет при появлении индикатора в DOM
  startTimer();
});

onUnmounted(() => {
  // Останавливаем интервал при исчезновении (когда пошел текст)
  stopTimer();
});
</script>

<style scoped>
/* Дополнительная плавная анимация для появления */
.animate-in {
  animation-fill-mode: forwards;
}

@keyframes bounce {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-3px); }
}

.animate-bounce {
  animation: bounce 0.8s infinite;
}
</style>