<!-- live-context-ai-chat/frontend/src/components/chat/TokenEstimator.vue -->
<template>
  <div 
    v-if="workspace"
    class="flex items-center gap-2 px-3 py-2 rounded-lg bg-crust/50 border border-borderLine/30 text-xs text-subtext/80 select-none w-full transition-all"
    :class="{ 'opacity-60': workspaceStore.isCountingTokens }"
  >
    <!-- Иконка процессора: крутится, когда идет подсчет на сервере -->
    <Cpu
      class="w-3.5 h-3.5 transition-colors duration-300"
      :class="workspaceStore.isCountingTokens ? 'text-accent animate-pulse' : 'text-accent/80'"
    />

    <div class="flex items-center gap-1.5 flex-wrap">
      <span class="font-medium">{{ localeStore.t('chat.contextWeight') }}</span>

      <!-- Точное число из стора -->
      <span
        class="font-mono font-bold transition-all duration-150 text-accent"
        :class="{ 'scale-110': workspaceStore.isCountingTokens }"
      >
        {{ formattedTokens }}
      </span>
      <span class="text-[10px] text-subtext/40 font-mono">tokens</span>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue';
import { Cpu, AlertTriangle } from 'lucide-vue-next';
import { useWorkspaceStore } from '@/stores/workspaceStore.js';
import { useLocaleStore } from '@/stores/localeStore.js';

const props = defineProps({
  workspace: {
    type: Object,
    required: true
  }
});

const workspaceStore = useWorkspaceStore();
const localeStore = useLocaleStore();

// Берем общее число токенов напрямую из стора (рассчитано бэкендом через tiktoken)
const totalTokens = computed(() => workspaceStore.tokenInfo.total || 0);

// Форматирование чисел (12 500)
const formattedTokens = computed(() => {
  return new Intl.NumberFormat('ru-RU').format(totalTokens.value);
});


</script>

<style scoped>
.animate-pulse {
  animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}
</style>