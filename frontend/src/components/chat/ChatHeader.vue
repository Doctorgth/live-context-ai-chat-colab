<template>
  <div
    v-if="currentWorkspace"
    class="sticky top-0 z-30 flex items-center justify-between px-4 py-2 bg-crust border-b border-borderLine/30 transition-colors duration-300"
  >
    <div class="flex items-center gap-3 min-w-0">
      <button
        @click="uiStore.toggleLeftSidebar"
        class="p-1.5 rounded-lg hover:bg-crust text-subtext transition-colors"
        :title="uiStore.leftSidebarCollapsed ? localeStore.t('header.expandProjects') : localeStore.t('header.collapseProjects')"
      >
        <PanelLeftOpen v-if="uiStore.leftSidebarCollapsed" class="w-4 h-4" />
        <PanelLeftClose v-else class="w-4 h-4" />
      </button>

      <MessageSquare class="w-4 h-4 text-accent flex-shrink-0" />

      <h1 class="text-sm font-bold text-text truncate" :title="currentWorkspace.name">
        {{ currentWorkspace.name }}
      </h1>

      <button
        @click="handleRenameHeader"
        class="p-1 rounded hover:bg-crust/50 text-subtext/60 hover:text-accent transition-colors flex-shrink-0"
        :title="localeStore.t('header.renameProject')"
      >
        <Pencil class="w-3.5 h-3.5" />
      </button>

      <span
        v-if="settingsStore.isDirty"
        class="flex items-center gap-1.5 text-[9px] font-bold bg-yellow-500/10 text-yellow-600 px-2 py-0.5 rounded-full border border-yellow-500/20"
      >
        <span class="w-1 h-1 rounded-full bg-yellow-500 animate-pulse"></span>
        {{ localeStore.t('header.changed') }}
      </span>
    </div>

    <div class="flex items-center gap-2.5 flex-shrink-0">
      <!-- Бейджи активных FS-режимов -->
      <span
        v-if="currentWorkspace.memory_enabled"
        class="px-1.5 py-0.5 rounded text-[9px] font-bold uppercase bg-purple-500/15 text-purple-300 border border-purple-500/30"
      >
        FS-Memory
      </span>
      <span
        v-if="currentWorkspace.optimize_enabled"
        class="px-1.5 py-0.5 rounded text-[9px] font-bold uppercase bg-sky-500/15 text-sky-300 border border-sky-500/30"
      >
        FS-Optimize
      </span>

      <!-- Статус модели -->
      <span
        class="px-2 py-0.5 rounded text-[10px] font-mono border truncate max-w-[160px]"
        :class="modelStatus.loaded
          ? 'bg-green-500/10 text-green-400 border-green-500/25'
          : (modelStatus.mock_mode ? 'bg-amber-500/10 text-amber-400 border-amber-500/25' : 'bg-surface text-subtext/60 border-borderLine/40')"
        :title="modelStatus.loaded_model_name || ''"
      >
        {{ modelStatus.loaded ? modelStatus.loaded_model_name : (modelStatus.mock_mode ? 'Mock LLM' : 'No Model') }}
      </span>

      <div class="w-[1px] h-4 bg-borderLine/20"></div>

      <button
        @click="localeStore.toggleLang"
        class="px-1.5 py-1.5 rounded-lg hover:bg-surface/50 text-subtext font-mono text-[11px] font-bold transition-all uppercase"
        :title="localeStore.t('header.langToggle')"
      >
        {{ localeStore.currentLang }}
      </button>

      <div class="w-[1px] h-4 bg-borderLine/20"></div>

      <button
        @click="themeStore.toggleTheme"
        class="p-1.5 rounded-lg hover:bg-surface/50 text-subtext transition-all duration-300"
        :title="themeTooltip"
      >
        <Lightbulb
          v-if="themeStore.currentTheme === 'light'"
          class="w-4 h-4 text-yellow-500 fill-yellow-500 drop-shadow-[0_0_8px_rgba(234,179,8,0.5)]"
        />
        <LightbulbOff
          v-else-if="themeStore.currentTheme === 'dark'"
          class="w-4 h-4 text-subtext/40"
        />
        <Palette
          v-else
          class="w-4 h-4 text-accent"
        />
      </button>

      <div class="w-[1px] h-4 bg-borderLine/20"></div>

      <button
        @click="uiStore.toggleRightSidebar"
        class="p-1.5 rounded-lg hover:bg-crust text-subtext transition-colors"
        :title="uiStore.rightSidebarCollapsed ? localeStore.t('header.expandSettings') : localeStore.t('header.collapseSettings')"
      >
        <PanelRightOpen v-if="uiStore.rightSidebarCollapsed" class="w-4 h-4" />
        <PanelRightClose v-else class="w-4 h-4" />
      </button>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue';
import {
  Lightbulb, LightbulbOff, MessageSquare, Palette,
  PanelLeftClose, PanelLeftOpen, PanelRightClose, PanelRightOpen, Pencil
} from 'lucide-vue-next';
import { useWorkspaceStore } from '@/stores/workspaceStore.js';
import { useSettingsStore } from '@/stores/settingsStore.js';
import { useUiStore } from '@/stores/uiStore.js';
import { useThemeStore } from '@/stores/themeStore.js';
import { useLocaleStore } from '@/stores/localeStore.js';

const uiStore = useUiStore();
const themeStore = useThemeStore();
const localeStore = useLocaleStore();
const workspaceStore = useWorkspaceStore();
const settingsStore = useSettingsStore();

const currentWorkspace = computed(() => workspaceStore.currentWorkspace);
const modelStatus = computed(() => workspaceStore.modelStatus);

const themeTooltip = computed(() => {
  if (themeStore.currentTheme === 'light') return localeStore.t('header.tooltipDarkTheme');
  if (themeStore.currentTheme === 'dark') return localeStore.t('header.tooltipCustomTheme');
  return localeStore.t('header.tooltipLightTheme');
});

const handleRenameHeader = () => {
  if (currentWorkspace.value) {
    workspaceStore.openRenameModal(currentWorkspace.value);
  }
};
</script>