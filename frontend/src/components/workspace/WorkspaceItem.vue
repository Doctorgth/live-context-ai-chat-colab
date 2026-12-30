<!-- frontend/src/components/workspace/WorkspaceItem.vue -->
<template>
  <div
    class="group relative flex items-center gap-3 px-3 py-1.5 rounded-xl cursor-pointer transition-all duration-200 border select-none"
    draggable="true"
    :class="[
      isActive
        ? 'bg-accent/10 border-accent/40 shadow-sm'
        : 'bg-transparent border-transparent hover:bg-surface/30'
    ]"
    @click="$emit('select', workspace.id)"
  >
    <!-- Иконка папки/проекта -->
    <div
      class="flex-shrink-0 w-8 h-8 rounded-lg flex items-center justify-center transition-colors"
      :class="isActive ? 'bg-subtext/20 text-text' : 'bg-crust text-subtext group-hover:text-text'"
    >
      <Folder v-if="!isActive" class="w-4 h-4" />
      <FolderOpen v-else class="w-4 h-4" />
    </div>

    <!-- Текстовая информация -->
    <div class="flex-1 min-w-0 pr-12">
      <h4
        class="text-sm font-semibold truncate"
        :class="isActive ? 'text-text font-bold' : 'text-subtext/80 group-hover:text-text'"
      >
        {{ workspace.name }}
      </h4>
      <div class="flex items-center gap-1.5 mt-0.5 opacity-60">
        <span class="text-[9px] font-mono tracking-tighter text-subtext truncate">
          {{ workspace.messages_count || 0 }} msg
          <template v-if="workspace.memory_enabled"> • 🧠 {{ workspace.memory_count || 0 }}</template>
        </span>
      </div>
    </div>

    <!-- Панель быстрых действий (появляется при наведении) -->
    <div
      class="absolute right-2 flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity duration-150"
      @click.stop
    >


      <!-- Кнопка клонирования -->
      <button
        @click.stop="$emit('clone', workspace)"
        class="p-1.5 rounded-md hover:bg-surface text-subtext hover:text-accent transition-colors"
        :title="localeStore.currentLang === 'ru' ? 'Клонировать проект' : 'Clone project'"
      >
        <Copy class="w-3.5 h-3.5" />
      </button>

      <!-- Кнопка удаления -->
      <button
        @click.stop="$emit('delete', workspace.id)"
        class="p-1.5 rounded-md hover:bg-red-500/10 text-subtext hover:text-red-400 transition-colors"
        :title="localeStore.currentLang === 'ru' ? 'Удалить проект' : 'Delete project'"
      >
        <Trash2 class="w-3.5 h-3.5" />
      </button>
    </div>

    <!-- Маленький индикатор активного состояния в виде точки -->
    <div
      v-if="isActive"
      class="absolute -left-1 w-1 h-4 bg-accent rounded-r-full shadow-[0_0_8px_rgba(243,139,168,0.5)]"
    ></div>
  </div>
</template>

<script setup>
import { Folder, FolderOpen, Copy, Trash2, Pencil } from 'lucide-vue-next';
import { useLocaleStore } from '@/stores/localeStore.js';

const localeStore = useLocaleStore();

const props = defineProps({
  workspace: {
    type: Object,
    required: true
  },
  isActive: {
    type: Boolean,
    default: false
  }
});

defineEmits(['select', 'clone', 'delete', 'rename']);
</script>