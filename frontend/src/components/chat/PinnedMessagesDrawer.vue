<!-- live-context-ai-chat/frontend/src/components/chat/PinnedMessagesDrawer.vue -->
<template>
  <div 
    v-if="pinnedMessages.length > 0" 
    class="border border-borderLine/40 rounded-lg overflow-hidden bg-mantle/70 backdrop-blur-sm shadow-lg transition-all duration-200"
  >
    <!-- Шапка аккордеона / Кнопка переключения видимости -->
    <button 
      @click="isExpanded = !isExpanded"
      class="flex items-center justify-between w-full px-3 py-2 text-xs font-semibold text-text hover:bg-surface/40 transition-colors duration-150 text-left select-none"
    >
      <div class="flex items-center gap-2">
        <!-- Световой пульсирующий индикатор наличия закрепов -->
        <Pin class="w-3.5 h-3.5 text-accent animate-pulse" />
        <span>{{ localeStore.t('chat.pinnedTitle') }} ({{ pinnedMessages.length }})</span>
      </div>
      <ChevronDown
        class="w-3.5 h-3.5 text-subtext transition-transform duration-200"
        :class="{ 'rotate-180': isExpanded }"
      />
    </button>

    <!-- Разворачивающийся контейнер со списком закрепов -->
    <div
      v-show="isExpanded"
      class="border-t border-borderLine/20 max-h-48 overflow-y-auto divide-y divide-borderLine/10"
    >
      <div
        v-for="msg in pinnedMessages"
        :key="msg.id"
        class="flex items-start justify-between gap-3 p-2.5 text-xs hover:bg-surface/10 transition-colors"
      >
        <div class="flex-1 min-w-0">
          <div class="flex items-center gap-1.5 mb-0.5">
            <span
              class="font-semibold text-[11px]"
              :class="msg.role === 'user' ? 'text-subtext' : 'text-accent'"
            >
              {{ msg.role === 'user' ? localeStore.t('chat.user') : localeStore.t('chat.assistant') }}
            </span>
            <span class="text-[9px] text-subtext/40">#{{ msg.id }}</span>
          </div>
          <!-- Короткий сниппет текста с ограничением ширины и тултипом -->
          <p
            class="text-text/80 truncate font-mono text-[11px] leading-relaxed"
            :title="msg.content"
          >
            {{ msg.content }}
          </p>
        </div>

        <!-- Кнопка быстрого удаления сообщения из закрепов -->
        <button
          @click="unpinMessage(msg)"
          class="text-subtext hover:text-red-400 p-1 rounded hover:bg-surface/50 transition-colors self-center flex-shrink-0"
          :title="localeStore.t('chat.unpin')"
        >
          <PinOff class="w-3.5 h-3.5" />
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue';
import { Pin, PinOff, ChevronDown } from 'lucide-vue-next';
import { useChatStore } from '@/stores/chatStore.js';
import { useWorkspaceStore } from '@/stores/workspaceStore.js';
import { useLocaleStore } from '@/stores/localeStore.js';

const chatStore = useChatStore();
const workspaceStore = useWorkspaceStore();
const localeStore = useLocaleStore();

const isExpanded = ref(false);

// Реактивный список закрепленных сообщений из истории активного воркспейса
const pinnedMessages = computed(() => {
  return chatStore.chat_history.filter(m => m.is_important);
});

// Открепление сообщения через вызов экшена стора
const unpinMessage = async (msg) => {
  const workspaceId = workspaceStore.currentWorkspaceId;
  if (workspaceId) {
    await chatStore.toggleMessagePin(workspaceId, msg);
  }
};
</script>