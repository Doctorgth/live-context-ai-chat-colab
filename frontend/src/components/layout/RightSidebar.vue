<template>
  <aside
    class="h-full bg-mantle border-l border-borderLine/30 flex flex-col z-20 transition-all duration-300 overflow-hidden"
    :class="uiStore.rightSidebarCollapsed ? 'w-0 border-none' : 'w-80'"
  >
    <!-- Переключатель вкладок: Настройки | Память -->
    <div class="p-3 border-b border-borderLine/20 bg-crust/30 flex flex-col gap-2">
      <div class="grid grid-cols-2 gap-1 p-1 bg-crust rounded-xl border border-borderLine/30">
        <button
          @click="activeTab = 'settings'"
          class="py-1.5 px-2 text-xs font-bold rounded-lg transition-all flex items-center justify-center gap-1.5"
          :class="activeTab === 'settings' ? 'bg-accent text-crust shadow-sm' : 'text-subtext hover:text-text'"
        >
          <Settings class="w-3.5 h-3.5" />
          {{ localeStore.t('settings.tabSettings') }}
        </button>
        <button
          @click="activeTab = 'memory'"
          class="py-1.5 px-2 text-xs font-bold rounded-lg transition-all flex items-center justify-center gap-1.5"
          :class="activeTab === 'memory' ? 'bg-accent text-crust shadow-sm' : 'text-subtext hover:text-text'"
        >
          <Brain class="w-3.5 h-3.5" />
          <span>{{ localeStore.t('settings.tabMemory') }}</span>
          <span
            v-if="memoryCount > 0"
            class="px-1.5 py-0 rounded-full text-[9px] font-mono"
            :class="activeTab === 'memory' ? 'bg-crust/25 text-crust' : 'bg-accent/15 text-accent'"
          >
            {{ memoryCount }}
          </span>
        </button>
      </div>
    </div>

    <!-- Содержимое вкладок -->
    <div class="flex-1 overflow-y-auto p-3.5 custom-scrollbar space-y-4">
      <template v-if="workspaceStore.currentWorkspace">
        <template v-if="activeTab === 'settings'">
          <DriveSettings />
          <ModelSettings />
          <FsModesSettings />
          <ModelParameters />
          <ContextSettings />
        </template>

        <MemoryPanel v-else />
      </template>

      <div v-else class="h-full flex flex-col items-center justify-center text-center opacity-20 p-10">
        <Settings2 class="w-12 h-12 mb-4" />
        <p class="text-xs italic">{{ localeStore.t('settings.noWorkspaceSelected') }}</p>
      </div>
    </div>

    <!-- Нижняя панель сохранения настроек диалога (только на вкладке Настройки) -->
    <div
      v-if="workspaceStore.currentWorkspace && activeTab === 'settings'"
      class="p-3.5 bg-crust/50 border-t border-borderLine/30 flex flex-col gap-2"
    >
      <div v-if="settingsStore.isDirty" class="flex items-center justify-center gap-2 mb-0.5 animate-pulse">
        <span class="w-1.5 h-1.5 rounded-full bg-yellow-500"></span>
        <span class="text-[10px] font-bold text-yellow-500 uppercase tracking-tighter">{{ localeStore.t('settings.dirtyAlert') }}</span>
      </div>

      <div class="flex gap-2">
        <button
          @click="settingsStore.rollbackDraft"
          :disabled="!settingsStore.isDirty"
          class="flex-1 py-2 text-xs font-semibold rounded-lg border border-borderLine/50 text-subtext hover:bg-surface/50 transition-all disabled:opacity-20"
        >
          {{ localeStore.t('settings.reset') }}
        </button>

        <button
          @click="handleSave"
          :disabled="!settingsStore.isDirty || isSaving"
          class="flex-[2] py-2 text-xs font-bold rounded-lg transition-all flex items-center justify-center gap-2"
          :class="settingsStore.isDirty
            ? 'bg-accent text-crust shadow-lg shadow-accent/20 hover:scale-[1.02] active:scale-95'
            : 'bg-surface text-subtext/30 cursor-not-allowed'"
        >
          <Save v-if="!isSaving" class="w-3.5 h-3.5" />
          <Loader2 v-else class="w-3.5 h-3.5 animate-spin" />
          {{ isSaving ? localeStore.t('settings.saving') : localeStore.t('settings.save') }}
        </button>
      </div>
    </div>
  </aside>
</template>

<script setup>
import { computed, ref, watch } from 'vue';
import { Brain, Loader2, Save, Settings, Settings2 } from 'lucide-vue-next';
import { useWorkspaceStore } from '@/stores/workspaceStore.js';
import { useSettingsStore } from '@/stores/settingsStore.js';
import { useUiStore } from '@/stores/uiStore.js';
import { useLocaleStore } from '@/stores/localeStore.js';

import DriveSettings from '@/components/settings/DriveSettings.vue';
import ModelSettings from '@/components/settings/ModelSettings.vue';
import FsModesSettings from '@/components/settings/FsModesSettings.vue';
import ModelParameters from '@/components/settings/ModelParameters.vue';
import ContextSettings from '@/components/settings/ContextSettings.vue';
import MemoryPanel from '@/components/settings/MemoryPanel.vue';

const uiStore = useUiStore();
const localeStore = useLocaleStore();
const workspaceStore = useWorkspaceStore();
const settingsStore = useSettingsStore();

const activeTab = ref('settings');
const isSaving = ref(false);
const memoryCount = computed(() => workspaceStore.currentWorkspace?.memory?.length || 0);

const handleSave = async () => {
  if (!settingsStore.isDirty || isSaving.value) return;
  isSaving.value = true;
  try {
    const wsId = workspaceStore.currentWorkspaceId;
    await workspaceStore.updateWorkspaceSettings(wsId, settingsStore.draftSettings);
    settingsStore.initDraft(workspaceStore.currentWorkspace);
  } catch (err) {
    console.error('Ошибка при сохранении настроек:', err);
  } finally {
    isSaving.value = false;
  }
};

watch(
  [() => workspaceStore.currentWorkspaceId, () => workspaceStore.currentWorkspace],
  ([newId, newWs]) => {
    if (newId && newWs) {
      settingsStore.initDraft(newWs);
    }
  },
  { immediate: true }
);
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