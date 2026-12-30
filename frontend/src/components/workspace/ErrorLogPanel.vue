<!-- live-context-ai-chat/frontend/src/components/workspace/ErrorLogPanel.vue -->
<template>
  <div class="mt-auto border-t border-borderLine/30 bg-crust/50">
    <!-- Шапка панели логов -->
    <div 
      class="flex items-center justify-between px-4 py-3 cursor-pointer hover:bg-surface/20 transition-colors"
      @click="isExpanded = !isExpanded"
    >
      <div class="flex items-center gap-2">
        <!-- Иконка с индикатором (красная точка, если есть логи) -->
        <div class="relative">
          <AlertCircle 
            class="w-4 h-4" 
            :class="logs.length > 0 ? 'text-accent' : 'text-subtext/40'" 
          />
          <span 
            v-if="logs.length > 0" 
            class="absolute -top-1 -right-1 w-2 h-2 bg-accent rounded-full animate-pulse shadow-[0_0_5px_rgba(243,139,168,0.8)]"
          ></span>
        </div>
        <span class="text-xs font-bold uppercase tracking-wider text-subtext/80">{{ localeStore.t('sidebar.errorLog') }}</span>
      </div>

      <div class="flex items-center gap-2">
        <!-- Кнопка очистки (только если есть логи) -->
        <button 
          v-if="logs.length > 0 && isExpanded"
          @click.stop="logStore.clearLogs"
          class="p-1 rounded hover:bg-accent/10 text-subtext/40 hover:text-accent transition-colors"
          :title="localeStore.t('sidebar.clearAll')"
        >
          <Trash2 class="w-3.5 h-3.5" />
        </button>
        
        <ChevronDown 
          class="w-4 h-4 text-subtext/40 transition-transform duration-200"
          :class="{ 'rotate-180': isExpanded }"
        />
      </div>
    </div>

    <!-- Разворачиваемое содержимое -->
    <div 
      v-show="isExpanded"
      class="border-t border-borderLine/20 max-h-60 overflow-y-auto custom-scrollbar bg-crust"
    >
      <div v-if="logs.length === 0" class="p-6 text-center">
        <p class="text-[11px] text-subtext/30 italic">{{ localeStore.t('sidebar.noErrors') }}</p>
      </div>

      <div v-else class="divide-y divide-borderLine/10">
        <div
          v-for="(log, index) in logs"
          :key="index"
          class="p-3 hover:bg-surface/10 transition-colors"
        >
          <p class="text-[11px] font-mono leading-relaxed text-accent/90 break-words">
            {{ log }}
          </p>
        </div>
      </div>

      <!-- Кнопка синхронизации с бэкендом -->
      <div v-if="logs.length > 0" class="p-2 border-t border-borderLine/10 bg-mantle/30">
        <button
          @click="logStore.fetchLogs"
          class="w-full py-1.5 text-[10px] text-subtext/50 hover:text-subtext flex items-center justify-center gap-1 transition-colors"
        >
          <RefreshCw class="w-3 h-3" :class="{ 'animate-spin': logStore.isLoading }" />
          {{ localeStore.t('sidebar.syncServer') }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue';
import { AlertCircle, ChevronDown, Trash2, RefreshCw } from 'lucide-vue-next';
import { useLogStore } from '@/stores/logStore.js';
import { useLocaleStore } from '@/stores/localeStore.js';

const logStore = useLogStore();
const localeStore = useLocaleStore();
const isExpanded = ref(false);

// Реактивный список логов из Pinia
const logs = computed(() => logStore.logs);
</script>

<style scoped>
.custom-scrollbar::-webkit-scrollbar {
  width: 4px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: #313244;
  border-radius: 10px;
}

.animate-pulse {
  animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: .5; }
}
</style>