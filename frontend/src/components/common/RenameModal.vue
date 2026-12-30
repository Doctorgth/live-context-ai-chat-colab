<!-- frontend/src/components/common/RenameModal.vue -->
<template>
  <transition name="fade">
    <div
      v-if="workspaceStore.showRenameModal"
      class="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-crust/80 backdrop-blur-sm"
      @click.self="close"
    >
      <div class="bg-mantle w-full max-w-sm rounded-2xl border border-borderLine shadow-2xl p-5 flex flex-col gap-4 animate-in fade-in zoom-in-95 duration-150">
        <div class="flex items-center gap-2">
          <Pencil class="w-4 h-4 text-accent" />
          <h3 class="text-xs font-bold uppercase tracking-wider text-text">{{ localeStore.t('modals.renameTitle') }}</h3>
        </div>

        <div class="flex flex-col gap-1.5">
          <label class="text-[10px] text-subtext/60 ml-1">{{ localeStore.t('modals.renameLabel') }}</label>
          <input
            type="text"
            v-model="renameInput"
            @keydown.enter="confirm"
            ref="inputRef"
            :placeholder="localeStore.t('modals.renamePlaceholder')"
            class="w-full bg-crust border border-borderLine/50 rounded-lg px-3 py-2 text-sm text-text focus:border-accent/50 focus:ring-1 focus:ring-accent/20 outline-none transition-all"
          />
        </div>

        <div class="flex gap-2 justify-end mt-2">
          <button
            @click="close"
            class="px-4 py-2 text-xs font-semibold text-subtext hover:bg-surface rounded-lg border border-borderLine/40 transition-colors"
          >
            {{ localeStore.t('modals.renameCancel') }}
          </button>
          <button
            @click="confirm"
            :disabled="!renameInput.trim() || renameInput.trim() === workspaceStore.renameTarget?.name"
            class="px-5 py-2 text-xs font-bold bg-accent text-crust rounded-lg hover:scale-[1.02] active:scale-95 transition-all shadow-lg shadow-accent/20 disabled:opacity-30 disabled:scale-100 disabled:shadow-none"
          >
            {{ localeStore.t('modals.renameSave') }}
          </button>
        </div>
      </div>
    </div>
  </transition>
</template>

<script setup>
import { ref, watch, nextTick } from 'vue';
import { Pencil } from 'lucide-vue-next';
import { useWorkspaceStore } from '@/stores/workspaceStore.js';
import { useSettingsStore } from '@/stores/settingsStore.js';
import { useLocaleStore } from '@/stores/localeStore.js';

const workspaceStore = useWorkspaceStore();
const settingsStore = useSettingsStore();
const localeStore = useLocaleStore();

const renameInput = ref('');
const inputRef = ref(null);

// Следим за открытием окна, чтобы подставить имя и сфокусировать инпут
watch(() => workspaceStore.showRenameModal, (isOpen) => {
  if (isOpen && workspaceStore.renameTarget) {
    renameInput.value = workspaceStore.renameTarget.name;
    nextTick(() => {
      inputRef.value?.focus();
      inputRef.value?.select();
    });
  }
});

const close = () => {
  workspaceStore.showRenameModal = false;
};

const confirm = async () => {
  const name = renameInput.value.trim();
  if (name && workspaceStore.renameTarget && name !== workspaceStore.renameTarget.name) {
    try {
      await workspaceStore.updateWorkspaceSettings(workspaceStore.renameTarget.id, { name });

      // Если у нас открыт черновик этого проекта в правой панели, обновим его
      if (settingsStore.draftSettings && settingsStore.draftSettings.id === workspaceStore.renameTarget.id) {
        settingsStore.updateField('name', name);
        settingsStore.initDraft(workspaceStore.currentWorkspace);
      }
      close();
    } catch (err) {
      console.error(err);
    }
  }
};
</script>

<style scoped>
.fade-enter-active, .fade-leave-active {
  transition: opacity 0.15s ease;
}
.fade-enter-from, .fade-leave-to {
  opacity: 0;
}
</style>