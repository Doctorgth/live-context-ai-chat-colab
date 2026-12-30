<template>
  <Teleport to="body">
    <div class="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-crust/80 backdrop-blur-sm" @click.self="$emit('close')">
      <div class="bg-mantle w-full max-w-2xl h-[75vh] rounded-2xl border border-borderLine shadow-2xl flex flex-col overflow-hidden">
        <div class="p-4 border-b border-borderLine/30 flex items-center justify-between bg-crust/40">
          <div class="flex items-center gap-2">
            <FolderTree class="w-5 h-5 text-accent" />
            <h2 class="text-sm font-bold uppercase tracking-widest text-text">{{ localeStore.t('files.title') }}</h2>
          </div>
          <button @click="$emit('close')" class="p-1 text-subtext hover:text-accent transition-colors">
            <X class="w-5 h-5" />
          </button>
        </div>

        <div class="p-3 bg-crust/20 border-b border-borderLine/20">
          <div class="flex items-center gap-2 bg-crust rounded-lg px-3 py-1.5 border border-borderLine/50 focus-within:border-accent/40">
            <input
              type="text"
              v-model="pathInput"
              @keydown.enter="navigateTo(pathInput)"
              class="flex-1 bg-transparent border-none focus:ring-0 text-xs font-mono text-text outline-none"
              :placeholder="localeStore.t('files.placeholder')"
            />
            <CornerDownLeft class="w-3.5 h-3.5 text-subtext/40" />
          </div>
          <FileBreadcrumbs :path="currentPath" @navigate="navigateTo" />
        </div>

        <div class="flex-1 overflow-y-auto p-3 custom-scrollbar bg-base/10">
          <div v-if="isLoading" class="h-full flex items-center justify-center opacity-30">
            <Loader2 class="w-8 h-8 animate-spin" />
          </div>
          <div v-else-if="items.length > 0" class="flex flex-col gap-0.5">
            <div
              v-for="item in items"
              :key="item.path"
              @click="handleItemClick(item)"
              class="flex items-center justify-between gap-2 py-1.5 px-2.5 rounded-lg cursor-pointer hover:bg-surface/40 transition-colors"
            >
              <div class="flex items-center gap-2 min-w-0">
                <Folder v-if="item.is_dir" class="w-4 h-4 text-accent/80 flex-shrink-0" />
                <Cpu v-else-if="item.is_model" class="w-4 h-4 text-green-400 flex-shrink-0" />
                <FileCode v-else class="w-4 h-4 text-subtext/50 flex-shrink-0" />
                <span
                  class="text-xs truncate font-mono"
                  :class="item.is_dir || item.is_model ? 'text-text font-semibold' : 'text-subtext/60'"
                >
                  {{ item.name }}
                </span>
              </div>
              <span v-if="!item.is_dir" class="text-[10px] font-mono text-subtext/50 flex-shrink-0">
                {{ (item.size / (1024 * 1024)).toFixed(1) }} MB
              </span>
            </div>
          </div>
          <div v-else class="h-full flex flex-col items-center justify-center opacity-20 italic text-sm">
            <FolderOpen class="w-12 h-12 mb-2" />
            {{ localeStore.t('files.empty') }}
          </div>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup>
import { onMounted, ref } from 'vue';
import { CornerDownLeft, Cpu, FileCode, Folder, FolderOpen, FolderTree, Loader2, X } from 'lucide-vue-next';
import { fetchDirectory } from '@/api/files.js';
import { useSettingsStore } from '@/stores/settingsStore.js';
import { useLocaleStore } from '@/stores/localeStore.js';
import FileBreadcrumbs from './FileBreadcrumbs.vue';

const emit = defineEmits(['close', 'select']);
const settingsStore = useSettingsStore();
const localeStore = useLocaleStore();

const currentPath = ref(settingsStore.lastExplorerPath || '');
const pathInput = ref(settingsStore.lastExplorerPath || '');
const items = ref([]);
const isLoading = ref(false);

const navigateTo = async (path) => {
  isLoading.value = true;
  try {
    const data = await fetchDirectory(path);
    items.value = data.items;
    currentPath.value = data.current_path;
    pathInput.value = data.current_path;
    settingsStore.lastExplorerPath = data.current_path;
  } catch (err) {
    console.error('Ошибка навигации:', err);
  } finally {
    isLoading.value = false;
  }
};

const handleItemClick = (item) => {
  if (item.is_dir) {
    navigateTo(item.path);
  } else {
    emit('select', item.path);
  }
};

onMounted(() => {
  navigateTo(currentPath.value);
});
</script>