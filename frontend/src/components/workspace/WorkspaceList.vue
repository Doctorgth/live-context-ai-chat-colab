<!-- live-context-ai-chat/frontend/src/components/workspace/WorkspaceList.vue -->
<template>
  <div class="flex flex-col h-full">
    <!-- Кнопка создания нового проекта -->
    <div class="px-4 mb-6">
      <button
        @click="handleCreate"
        :disabled="workspaceStore.isLoading"
        class="w-full flex items-center justify-start gap-3 py-2 px-4 bg-crust hover:bg-borderLine/20 text-text font-medium rounded-full border border-borderLine/40 transition-all active:scale-[0.98] disabled:opacity-50">
        <!-- Иконка плюса, теперь она просто серая и аккуратная -->
        <Plus class="w-4 h-4 text-subtext" />
        <span class="text-sm">{{ localeStore.t('sidebar.newProject') }}</span>
      </button>
    </div>

    <!-- Компонент поиска -->
    <GlobalSearch />

    <!-- Заголовок раздела -->
    <div class="px-6 mb-2 flex items-center justify-between">
      <span class="text-[10px] font-bold uppercase tracking-widest text-subtext/40">{{ localeStore.t('sidebar.workspaces') }}</span>
      <span class="text-[10px] font-mono text-subtext/30">{{ workspaces.length }}</span>
    </div>

    <!-- Список проектов -->
    <div class="flex-1 overflow-y-auto px-3 custom-scrollbar space-y-1">
      <!-- Загрузчик, если данных еще нет -->
      <div v-if="workspaceStore.isLoading && workspaces.length === 0" class="py-10 flex flex-col items-center gap-3 opacity-20">
        <Loader2 class="w-6 h-6 animate-spin" />
        <span class="text-xs">{{ localeStore.currentLang === 'ru' ? 'Загрузка...' : 'Loading...' }}</span>
      </div>

      <!-- Список элементов с поддержкой Drag & Drop -->
      <div v-else class="relative">
        <transition-group name="list" tag="div" class="space-y-1">
          <WorkspaceItem
            v-for="(ws, index) in sortedWorkspaces"
            :key="ws.id"
            :workspace="ws"
            :is-active="ws.id === workspaceStore.currentWorkspaceId"
            @select="handleSelect"
            @clone="handleClone"
            @delete="handleDelete"
            @rename="handleRename"
            @dragstart="handleDragStart(index, $event)"
            @dragover.prevent
            @dragenter="handleDragEnter(index, $event)"
            @dragend="handleDragEnd"
            :class="{ 'opacity-30 scale-[0.98] shadow-inner bg-crust/10': draggedIndex === index }"
            class="transition-all duration-300"
          />
        </transition-group>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref, watch } from 'vue';
import { Plus, Loader2 } from 'lucide-vue-next';
import { useWorkspaceStore } from '@/stores/workspaceStore.js';
import { useLocaleStore } from '@/stores/localeStore.js';
import WorkspaceItem from '@/components/workspace/WorkspaceItem.vue';
import GlobalSearch from '@/components/workspace/GlobalSearch.vue';

const workspaceStore = useWorkspaceStore();
const localeStore = useLocaleStore();

// Реактивный массив ID порядка сортировки
const workspacesOrder = ref([]);

// Чтение сохраненного порядка из localStorage
const loadOrder = () => {
  const stored = localStorage.getItem('workspaces-order');
  if (stored) {
    try {
      workspacesOrder.value = JSON.parse(stored);
    } catch (e) {
      workspacesOrder.value = [];
    }
  } else {
    workspacesOrder.value = [];
  }
};

// Загружаем сохраненный порядок
loadOrder();

// Следим за списком воркспейсов в сторе, чтобы синхронизировать workspacesOrder
watch(
  () => workspaceStore.workspaces,
  (newWorkspaces) => {
    if (!newWorkspaces || newWorkspaces.length === 0) return;

    const currentIds = newWorkspaces.map(w => w.id);
    let orderUpdated = false;

    // 1. Очищаем от удаленных ID
    let nextOrder = workspacesOrder.value.filter(id => currentIds.includes(id));
    if (nextOrder.length !== workspacesOrder.value.length) {
      orderUpdated = true;
    }

    // 2. Дописываем новые ID в конец
    currentIds.forEach(id => {
      if (!nextOrder.includes(id)) {
        nextOrder.push(id);
        orderUpdated = true;
      }
    });

    if (orderUpdated || workspacesOrder.value.length === 0) {
      workspacesOrder.value = nextOrder;
      localStorage.setItem('workspaces-order', JSON.stringify(nextOrder));
    }
  },
  { immediate: true, deep: true }
);

// Сортируем воркспейсы в соответствии с сохраненным массивом ID
const sortedWorkspaces = computed(() => {
  const storeWorkspaces = workspaceStore.workspaces || [];
  const order = workspacesOrder.value;
  if (!order || order.length === 0) return storeWorkspaces;

  return [...storeWorkspaces].sort((a, b) => {
    const idxA = order.indexOf(a.id);
    const idxB = order.indexOf(b.id);
    if (idxA === -1 && idxB === -1) return 0;
    if (idxA === -1) return 1;
    if (idxB === -1) return -1;
    return idxA - idxB;
  });
});

// Состояние перетаскиваемого элемента
const draggedIndex = ref(null);

const handleDragStart = (index, event) => {
  draggedIndex.value = index;
  event.dataTransfer.effectAllowed = 'move';
};

const handleDragEnter = (index, event) => {
  if (draggedIndex.value === null || draggedIndex.value === index) return;

  const list = [...sortedWorkspaces.value];
  const draggedItem = list[draggedIndex.value];

  // Переставляем элементы местами в массиве
  list.splice(draggedIndex.value, 1);
  list.splice(index, 0, draggedItem);

  // Обновляем текущий индекс перетаскивания
  draggedIndex.value = index;

  // Сохраняем новый порядок
  const nextOrder = list.map(w => w.id);
  workspacesOrder.value = nextOrder;
  localStorage.setItem('workspaces-order', JSON.stringify(nextOrder));
};

const handleDragEnd = () => {
  draggedIndex.value = null;
};

// Реактивный список из стора (оставим для обратной совместимости, если используется в шаблоне)
const workspaces = computed(() => workspaceStore.workspaces);

/**
 * Создать новый проект с дефолтным именем
 */
const handleCreate = async () => {
  try {
    const defaultName = `Диалог ${workspaces.value.length + 1}`;
    await workspaceStore.createNewWorkspace(defaultName);
  } catch (err) {
    // Ошибка залогируется стором автоматически
  }
};

/**
 * Переключить активный воркспейс
 */
const handleSelect = (id) => {
  workspaceStore.selectWorkspace(id);
};

/**
 * Клонировать выбранный воркспейс
 */
const handleClone = async (ws) => {
  try {
    await workspaceStore.cloneWorkspace(ws.id, ws.name);
  } catch (err) {}
};

/**
 * Открыть глобальную модалку удаления
 */
const handleDelete = (id) => {
  const target = workspaces.value.find(w => w.id === id);
  if (target) {
    workspaceStore.openDeleteModal(target);
  }
};

/**
 * Открыть глобальную модалку переименования
 */
const handleRename = (ws) => {
  workspaceStore.openRenameModal(ws);
};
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
.custom-scrollbar::-webkit-scrollbar-thumb:hover {
  background: #45475a;
}

/* Анимация перетаскивания элементов списка */
.list-move {
  transition: transform 0.4s cubic-bezier(0.25, 0.8, 0.25, 1);
}
</style>