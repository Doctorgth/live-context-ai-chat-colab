<template>
  <aside
    class="h-full bg-mantle border-r border-borderLine/30 flex flex-col z-20 overflow-hidden transition-all duration-300 relative"
    :class="uiStore.leftSidebarCollapsed ? 'w-0 border-none' : 'w-60'"
  >
    <div class="p-5 mb-1 flex flex-col gap-1 bg-crust/30 border-b border-borderLine/10">
      <div class="flex items-center justify-between">
        <h1 class="text-sm font-black uppercase tracking-tighter text-text">
          Live Chat
        </h1>
        <button
          @click="reloadPage"
          class="p-1 rounded hover:bg-surface text-subtext hover:text-accent transition-colors"
          :title="localeStore.t('sidebar.reload')"
        >
          <RefreshCw class="w-3.5 h-3.5" />
        </button>
      </div>
      <div class="flex items-center justify-between">
        <span class="text-[9px] font-bold text-accent uppercase tracking-widest leading-none">
          Colab Edition
        </span>
        <span
          class="text-[9px] font-mono px-1.5 py-0.5 rounded"
          :class="workspaceStore.driveStatus.connected ? 'bg-green-500/15 text-green-400' : 'bg-surface text-subtext/60'"
        >
          {{ workspaceStore.driveStatus.connected ? 'Drive' : 'Local VM' }}
        </span>
      </div>
    </div>

    <nav class="flex-1 overflow-hidden py-2">
      <WorkspaceList />
    </nav>

    <div class="px-4 py-2 border-t border-borderLine/10 flex justify-end gap-2 bg-crust/10">
      <a
        href="https://boosty.to/doctorgth"
        target="_blank"
        rel="noopener noreferrer"
        class="px-2 py-1 rounded-lg bg-orange-500/15 hover:bg-orange-500/25 border border-orange-500/30 text-orange-400 hover:text-orange-300 transition-all text-[11px] font-bold flex items-center gap-1 decoration-transparent"
        :title="localeStore.t('sidebar.boostyLink')"
      >
        <span>Boosty</span>
      </a>
      <a
        href="https://github.com/Doctorgth/live-context-ai-chat-colab"
        target="_blank"
        rel="noopener noreferrer"
        class="p-1.5 rounded-lg hover:bg-surface text-subtext hover:text-accent transition-all duration-200 text-xs flex items-center justify-center decoration-transparent"
        :title="localeStore.t('sidebar.authorSite')"
      >
        🌐
      </a>
      <button
        @click="themeStore.isThemeModalOpen = true"
        class="p-1.5 rounded-lg hover:bg-surface text-subtext hover:text-accent transition-all duration-200"
        :title="localeStore.t('sidebar.themeSettings')"
      >
        <Palette class="w-4 h-4" />
      </button>
    </div>

    <ErrorLogPanel />
  </aside>
</template>

<script setup>
import WorkspaceList from '@/components/workspace/WorkspaceList.vue';
import ErrorLogPanel from '@/components/workspace/ErrorLogPanel.vue';
import { useUiStore } from '@/stores/uiStore.js';
import { useThemeStore } from '@/stores/themeStore.js';
import { useLocaleStore } from '@/stores/localeStore.js';
import { useWorkspaceStore } from '@/stores/workspaceStore.js';
import { Palette, RefreshCw } from 'lucide-vue-next';

const uiStore = useUiStore();
const themeStore = useThemeStore();
const localeStore = useLocaleStore();
const workspaceStore = useWorkspaceStore();

const reloadPage = () => {
  window.location.reload();
};
</script>

<style scoped>
aside {
  transition: width 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}
</style>