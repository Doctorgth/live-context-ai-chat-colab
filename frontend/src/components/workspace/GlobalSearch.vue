<!-- frontend/src/components/workspace/GlobalSearch.vue -->
<template>
  <div class="px-4 mb-3 relative GlobalSearchContainer">
    <!-- Поисковая строка -->
    <div class="flex items-center gap-1.5 bg-crust rounded-xl px-3 py-1.5 border border-borderLine/30 focus-within:border-accent/50 transition-all shadow-inner">
      <Search class="w-3.5 h-3.5 text-subtext/60" />
      <input
        type="text"
        v-model="searchQuery"
        @input="handleInput"
        :placeholder="localeStore.t('sidebar.searchPlaceholder')"
        class="flex-1 bg-transparent border-none focus:ring-0 text-xs text-text outline-none p-0 placeholder:text-subtext/40"
      />
      <!-- Шестеренка настроек -->
      <button
        @click="showSettings = !showSettings"
        class="p-1 rounded hover:bg-surface text-subtext/60 hover:text-accent transition-colors"
        :class="{ 'text-accent bg-accent/5': showSettings }"
        :title="localeStore.t('search.options')"
      >
        <SlidersHorizontal class="w-3.5 h-3.5" />
      </button>
    </div>

    <!-- Выпадающее меню настроек поиска -->
    <div
      v-if="showSettings"
      class="absolute left-4 right-4 top-10 z-50 bg-mantle border border-borderLine/50 rounded-xl p-3 shadow-2xl flex flex-col gap-3 animate-in fade-in slide-in-from-top-2 duration-150"
    >
      <!-- Область поиска -->
      <div class="flex flex-col gap-1.5">
        <span class="text-[9px] font-bold text-subtext/50 uppercase tracking-wider">{{ localeStore.t('search.scope') }}</span>
        <div class="flex gap-4">
          <label class="flex items-center gap-1.5 text-xs text-text cursor-pointer select-none">
            <input
              type="radio"
              value="current"
              v-model="scope"
              @change="triggerSearch"
              class="w-3 h-3 text-accent focus:ring-accent accent-accent"
            />
            <span class="text-[11px]">{{ localeStore.t('search.current') }}</span>
          </label>
          <label class="flex items-center gap-1.5 text-xs text-text cursor-pointer select-none">
            <input
              type="radio"
              value="all"
              v-model="scope"
              @change="triggerSearch"
              class="w-3 h-3 text-accent focus:ring-accent accent-accent"
            />
            <span class="text-[11px]">{{ localeStore.t('search.all') }}</span>
          </label>
        </div>
      </div>

      <div class="h-[1px] bg-borderLine/10"></div>

      <!-- Чекбоксы параметров -->
      <div class="flex flex-col gap-2">
        <label class="flex items-center justify-between cursor-pointer select-none text-[11px] text-text hover:text-accent transition-colors">
          <span>{{ localeStore.t('search.exact') }}</span>
          <input
            type="checkbox"
            v-model="exactMatch"
            @change="triggerSearch"
            class="w-3.5 h-3.5 rounded border-borderLine text-accent focus:ring-accent accent-accent"
          />
        </label>

        <label class="flex items-center justify-between cursor-pointer select-none text-[11px] text-text hover:text-accent transition-colors">
          <span>{{ localeStore.t('search.case') }}</span>
          <input
            type="checkbox"
            v-model="caseSensitive"
            @change="triggerSearch"
            class="w-3.5 h-3.5 rounded border-borderLine text-accent focus:ring-accent accent-accent"
          />
        </label>
      </div>
    </div>

    <!-- Выпадашка результатов поиска -->
    <div
      v-if="searchQuery.trim() && showResults"
      class="absolute left-4 right-4 top-10 z-40 bg-mantle border border-borderLine rounded-xl shadow-2xl max-h-60 overflow-y-auto custom-scrollbar flex flex-col"
    >
      <!-- Лоадер -->
      <div v-if="isLoading" class="p-6 flex items-center justify-center gap-2 opacity-50">
        <Loader2 class="w-4 h-4 animate-spin text-accent" />
        <span class="text-xs">{{ localeStore.t('search.searching') }}</span>
      </div>

      <!-- Нет результатов -->
      <div v-else-if="results.length === 0" class="p-6 text-center text-xs text-subtext/40 italic">
        {{ localeStore.t('search.notFound') }}
      </div>

      <!-- Список результатов -->
      <div v-else class="divide-y divide-borderLine/10">
        <div
          v-for="res in results"
          :key="res.workspace_id + '-' + res.id"
          @click="goToMessage(res)"
          class="p-2.5 hover:bg-surface/30 cursor-pointer transition-colors text-left flex flex-col gap-1 min-w-0"
        >
          <div class="flex items-center justify-between gap-2">
            <span class="text-[9px] font-bold uppercase tracking-wider text-accent truncate max-w-[120px]">
              {{ getWorkspaceName(res.workspace_id) }}
            </span>
            <span class="text-[8px] font-mono text-subtext/30">#{{ res.id }}</span>
          </div>
          <p class="text-[11px] font-mono leading-snug text-text/80 line-clamp-2" :title="res.content">
            {{ res.content }}
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onUnmounted } from 'vue';
import { Search, SlidersHorizontal, Loader2 } from 'lucide-vue-next';
import { useWorkspaceStore } from '@/stores/workspaceStore.js';
import { useChatStore } from '@/stores/chatStore.js';
import { useLocaleStore } from '@/stores/localeStore.js';
import apiClient from '@/api/client.js';

const workspaceStore = useWorkspaceStore();
const localeStore = useLocaleStore();

const searchQuery = ref('');
const showSettings = ref(false);
const showResults = ref(false);
const scope = ref('current'); // 'current' или 'all'
const exactMatch = ref(false);
const caseSensitive = ref(false);

const results = ref([]);
const isLoading = ref(false);
let debounceTimer = null;

const getWorkspaceName = (wsId) => {
  const ws = workspaceStore.workspaces.find(w => w.id === wsId);
  return ws ? ws.name : localeStore.t('search.projectDefault');
};

const handleInput = () => {
  showResults.value = true;
  if (debounceTimer) clearTimeout(debounceTimer);
  debounceTimer = setTimeout(() => {
    triggerSearch();
  }, 400);
};

const triggerSearch = async () => {
  const q = searchQuery.value.trim();
  if (!q) {
    results.value = [];
    return;
  }

  isLoading.value = true;
  try {
    const params = {
      q,
      exact_match: exactMatch.value,
      case_sensitive: caseSensitive.value
    };

    if (scope.value === 'current' && workspaceStore.currentWorkspaceId) {
      params.workspace_id = workspaceStore.currentWorkspaceId;
    }

    const response = await apiClient.get('/search', { params });
    results.value = response.data.results || [];
  } catch (err) {
    console.error('[Search] Ошибка выполнения поиска:', err);
  } finally {
    isLoading.value = false;
  }
};

const goToMessage = async (res) => {
  showResults.value = false;
  searchQuery.value = '';

  // 1. Если воркспейс другой - переключаем
  if (workspaceStore.currentWorkspaceId !== res.workspace_id) {
    workspaceStore.selectWorkspace(res.workspace_id);
  }

  // 2. Просим чат загрузить контекст вокруг этого сообщения
  const chatStore = useChatStore();
  await chatStore.jumpToMessage(res.workspace_id, res.id);

  // 3. Скроллим к нему
  workspaceStore.targetMessageId = res.id;
};

// Скрывать результаты при клике вне зоны поиска
const closeResults = (e) => {
  if (!e.target.closest('.GlobalSearchContainer')) {
    showResults.value = false;
    showSettings.value = false;
  }
};
window.addEventListener('click', closeResults);

onUnmounted(() => {
  if (debounceTimer) clearTimeout(debounceTimer);
  window.removeEventListener('click', closeResults);
});
</script>

<style scoped>
.custom-scrollbar::-webkit-scrollbar {
  width: 4px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: #45475a;
  border-radius: 10px;
}
</style>