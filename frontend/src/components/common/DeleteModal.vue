<!-- frontend/src/components/common/DeleteModal.vue -->
<template>
  <transition name="fade">
    <div
      v-if="workspaceStore.showDeleteModal"
      class="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-crust/80 backdrop-blur-sm"
      @click.self="close"
    >
      <div class="bg-mantle w-full max-w-sm rounded-2xl border border-borderLine shadow-2xl p-5 flex flex-col gap-4 animate-in fade-in zoom-in-95 duration-150">
        <div class="flex items-center gap-2">
          <AlertTriangle class="w-4 h-4 text-red-500 animate-pulse" />
          <h3 class="text-xs font-bold uppercase tracking-wider text-text">{{ localeStore.t('modals.deleteTitle') }}</h3>
        </div>

        <div class="text-xs text-subtext leading-relaxed">
          {{ localeStore.t('modals.deleteConfirm') }}
          <span class="font-bold text-text">«{{ workspaceStore.deleteTarget?.name }}»</span>
          {{ localeStore.t('modals.deleteSubText') }}
        </div>

          <div class="flex gap-2 justify-end mt-2">
          <button
            @click="close"
            class="px-4 py-2 text-xs font-semibold text-subtext hover:bg-surface rounded-lg border border-borderLine/40 transition-colors"
          >
            {{ localeStore.t('modals.deleteCancel') }}
          </button>
          <button
            @click="confirm"
            class="px-5 py-2 text-xs font-bold bg-red-500 text-white rounded-lg hover:bg-red-600 active:scale-95 transition-all shadow-lg shadow-red-500/20"
          >
            {{ localeStore.t('modals.deleteConfirmBtn') }}
          </button>
        </div>
      </div>
    </div>
  </transition>
</template>

<script setup>
import { AlertTriangle } from 'lucide-vue-next';
import { useWorkspaceStore } from '@/stores/workspaceStore.js';
import { useLocaleStore } from '@/stores/localeStore.js';

const workspaceStore = useWorkspaceStore();
const localeStore = useLocaleStore();

const close = () => {
  workspaceStore.showDeleteModal = false;
};

const confirm = async () => {
  if (workspaceStore.deleteTarget) {
    try {
      await workspaceStore.deleteWorkspace(workspaceStore.deleteTarget.id);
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