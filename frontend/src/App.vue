<!-- live-context-ai-chat/frontend/src/App.vue -->
<template>
  <!-- Главный контейнер приложения на весь экран -->
  <div
    class="flex h-screen w-screen bg-base text-text overflow-hidden font-sans"
  >
    
    <!-- 1. Левая панель: Навигация и лог ошибок -->
    <LeftSidebar />

    <!-- 2. Центральная область: Чат -->
    <MainChatArea />

    <!-- 3. Правая панель: Настройки проекта -->
    <RightSidebar />

    <!-- Глобальные модальные окна -->
    <RenameModal />
    <DeleteModal />
    <ThemeConfigModal />

    <!-- Глобальный индикатор первичной загрузки приложения -->
    <div
      v-if="isInitialLoading"
      class="fixed inset-0 z-[9999] bg-base flex flex-col items-center justify-center gap-4"
    >
      <div class="w-12 h-12 border-4 border-accent/20 border-t-accent rounded-full animate-spin"></div>
      <div class="flex flex-col items-center gap-1">
        <p class="text-xs font-bold uppercase tracking-widest text-subtext/40 animate-pulse">
          {{ workspaceStore.isWaitingForServer ? 'Ожидание запуска сервера...' : 'Инициализация Live Context...' }}
        </p>
        <p v-if="workspaceStore.isWaitingForServer" class="text-[10px] text-accent/50 font-mono">Проверка соединения...</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue';
import { useWorkspaceStore } from '@/stores/workspaceStore.js';
import { useChatStore } from '@/stores/chatStore.js';
import { useLogStore } from '@/stores/logStore.js';
import { useThemeStore } from '@/stores/themeStore.js';

// Импорт основных блоков макета
import LeftSidebar from '@/components/layout/LeftSidebar.vue';
import MainChatArea from '@/components/layout/MainChatArea.vue';
import RightSidebar from '@/components/layout/RightSidebar.vue';

// Импорт глобальных модальных окон
import RenameModal from '@/components/common/RenameModal.vue';
import DeleteModal from '@/components/common/DeleteModal.vue';
import ThemeConfigModal from '@/components/common/ThemeConfigModal.vue';

const workspaceStore = useWorkspaceStore();
const chatStore = useChatStore();
const logStore = useLogStore();
const themeStore = useThemeStore();

const isInitialLoading = ref(true);

/**
 * Инициализация данных приложения при старте
 */
onMounted(async () => {
  const success = await workspaceStore.fetchWorkspaces();

  if (success) {
    try {
      await Promise.all([
        logStore.fetchLogs(),
        themeStore.fetchCustomTheme(),
        workspaceStore.fetchDriveStatus(),
        workspaceStore.fetchModelStatus(),
        workspaceStore.fetchPromptsConfig(),
        workspaceStore.fetchSystemPromptPresets(),
      ]);
    } catch (err) {
      console.error('[App] Ошибка загрузки начальных данных:', err);
    }

    setTimeout(() => {
      isInitialLoading.value = false;
    }, 350);
  }
});

/**
 * Очищаем историю сообщений в сторе при переключении воркспейса,
 * чтобы старые сообщения не мелькали до начала загрузки новых.
 */
watch(
  () => workspaceStore.currentWorkspaceId,
  (newId) => {
    chatStore.setHistory([]);
  }
);
</script>

<style>
/* Сброс стандартных отступов и установка высоты */
html, body, #app {
  height: 100%;
  margin: 0;
  padding: 0;
}

/* Принудительная плавная смена цветов на корневых элементах */
html, body {
  background-color: rgb(var(--color-base));
  color: rgb(var(--color-text));
  transition: background-color 0.3s ease, color 0.3s ease;
}

/* Глобальная стилизация скроллбаров для всего приложения */
::-webkit-scrollbar {
  width: 5px;
  height: 5px;
}

::-webkit-scrollbar-track {
  background: transparent;
}

::-webkit-scrollbar-thumb {
  background: rgb(var(--color-surface));
  border-radius: 10px;
}

::-webkit-scrollbar-thumb:hover {
  background: rgb(var(--color-border));
}

/* Утилита для скрытия скроллбара, если он не нужен */
.no-scrollbar::-webkit-scrollbar {
  display: none;
}

/* Базовые стили анимаций переходов */
.fade-enter-active, .fade-leave-active {
  transition: opacity 0.2s ease;
}
.fade-enter-from, .fade-leave-to {
  opacity: 0;
}
</style>