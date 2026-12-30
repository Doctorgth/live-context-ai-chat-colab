<template>
  <div class="flex flex-col gap-4 h-full">
    <!-- Предупреждение, если режим памяти выключен -->
    <div
      v-if="workspace && !workspace.memory_enabled"
      class="p-3 rounded-xl bg-amber-500/10 border border-amber-500/30 text-[11px] text-amber-400 flex items-start gap-2"
    >
      <AlertTriangle class="w-4 h-4 flex-shrink-0 mt-0.5" />
      <span>{{ localeStore.t('memoryPanel.disabledWarning') }}</span>
    </div>

    <!-- Глобальная цель диалога -->
    <div class="flex flex-col gap-2 p-4 bg-surface/20 rounded-xl border border-borderLine/30">
      <div class="flex items-center justify-between">
        <div class="flex items-center gap-2">
          <Target class="w-4 h-4 text-accent" />
          <h3 class="text-xs font-bold uppercase tracking-wider text-text">{{ localeStore.t('memoryPanel.goalTitle') }}</h3>
        </div>
      </div>

      <textarea
        v-model="goalInput"
        rows="3"
        :placeholder="localeStore.t('memoryPanel.goalPlaceholder')"
        class="w-full bg-crust border border-borderLine/50 rounded-lg p-2.5 text-xs text-text focus:border-accent/50 outline-none resize-y custom-scrollbar"
      ></textarea>

      <div class="flex justify-end gap-2">
        <button
          @click="saveGoal"
          :disabled="isSavingGoal"
          class="px-3 py-1.5 rounded-lg bg-accent text-crust text-[11px] font-bold hover:opacity-90 transition-all"
        >
          {{ goalSaved ? '✓' : localeStore.t('memoryPanel.saveGoal') }}
        </button>
      </div>
    </div>

    <!-- Список заметок памяти -->
    <div class="flex-1 flex flex-col gap-3 p-4 bg-surface/20 rounded-xl border border-borderLine/30 min-h-0">
      <div class="flex items-center justify-between">
        <div class="flex items-center gap-2">
          <Brain class="w-4 h-4 text-accent" />
          <h3 class="text-xs font-bold uppercase tracking-wider text-text">
            {{ localeStore.t('memoryPanel.notesTitle') }} ({{ memoryList.length }})
          </h3>
        </div>

        <div class="flex items-center gap-1.5">
          <button
            @click="showAddForm = !showAddForm"
            class="px-2 py-1 rounded-md bg-accent/15 text-accent hover:bg-accent hover:text-crust text-[10px] font-bold transition-colors"
          >
            {{ showAddForm ? '✕' : localeStore.t('memoryPanel.addNote') }}
          </button>
          <button
            v-if="memoryList.length > 0"
            @click="handleClearAll"
            class="px-2 py-1 rounded-md bg-red-500/10 text-red-400 hover:bg-red-500/20 text-[10px] font-semibold transition-colors"
            :title="localeStore.t('memoryPanel.clearAll')"
          >
            <Trash2 class="w-3 h-3" />
          </button>
        </div>
      </div>

      <!-- Форма добавления вручную -->
      <div v-if="showAddForm" class="flex flex-col gap-2 p-2.5 bg-crust/60 rounded-lg border border-accent/30">
        <textarea
          v-model="newNoteText"
          rows="3"
          placeholder="Факт, вывод или ограничение..."
          class="w-full bg-crust border border-borderLine/50 rounded-lg p-2 text-xs text-text outline-none focus:border-accent/50 resize-y"
        ></textarea>
        <div class="flex justify-end gap-2">
          <button @click="showAddForm = false" class="px-2.5 py-1 text-[10px] text-subtext hover:text-text">
            {{ localeStore.t('chat.cancel') }}
          </button>
          <button
            @click="handleAddNote"
            :disabled="!newNoteText.trim()"
            class="px-3 py-1 rounded bg-accent text-crust text-[10px] font-bold disabled:opacity-40"
          >
            {{ localeStore.t('chat.save') }}
          </button>
        </div>
      </div>

      <!-- Поиск -->
      <input
        v-model="searchQuery"
        type="text"
        :placeholder="localeStore.t('memoryPanel.searchPlaceholder')"
        class="w-full bg-crust border border-borderLine/40 rounded-lg px-2.5 py-1.5 text-xs text-text outline-none focus:border-accent/50"
      />

      <!-- Список карточек памяти -->
      <div class="flex-1 overflow-y-auto space-y-2 custom-scrollbar pr-1">
        <div v-if="filteredMemory.length === 0" class="py-8 text-center text-xs text-subtext/40 italic">
          {{ localeStore.t('memoryPanel.empty') }}
        </div>

        <div
          v-for="item in filteredMemory"
          :key="item.id"
          class="p-2.5 bg-crust/50 border border-borderLine/30 rounded-lg flex flex-col gap-1.5"
        >
          <div class="flex items-center justify-between">
            <span class="text-[10px] font-mono font-bold px-1.5 py-0.5 rounded bg-accent/15 text-accent">
              #{{ item.id }}
            </span>

            <div class="flex items-center gap-1">
              <button
                @click="startEdit(item)"
                class="p-1 rounded hover:bg-surface text-subtext hover:text-accent transition-colors"
                :title="localeStore.t('chat.edit')"
              >
                <Pencil class="w-3 h-3" />
              </button>
              <button
                @click="handleDeleteNote(item.id)"
                class="p-1 rounded hover:bg-red-500/15 text-subtext hover:text-red-400 transition-colors"
                :title="localeStore.t('chat.delete')"
              >
                <Trash2 class="w-3 h-3" />
              </button>
            </div>
          </div>

          <div v-if="editingId === item.id" class="flex flex-col gap-2">
            <textarea
              v-model="editingText"
              rows="3"
              class="w-full bg-crust border border-accent/50 rounded p-2 text-xs text-text outline-none resize-y"
            ></textarea>
            <div class="flex justify-end gap-1.5">
              <button @click="editingId = null" class="px-2 py-1 text-[10px] text-subtext">{{ localeStore.t('chat.cancel') }}</button>
              <button @click="saveEdit(item.id)" class="px-2.5 py-1 text-[10px] font-bold bg-accent text-crust rounded">{{ localeStore.t('chat.save') }}</button>
            </div>
          </div>

          <p v-else class="text-xs text-text/90 whitespace-pre-wrap leading-relaxed break-words">
            {{ item.content }}
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref, watch } from 'vue';
import { AlertTriangle, Brain, Pencil, Target, Trash2 } from 'lucide-vue-next';
import { useWorkspaceStore } from '@/stores/workspaceStore.js';
import { useLocaleStore } from '@/stores/localeStore.js';
import * as memoryApi from '@/api/memory.js';

const workspaceStore = useWorkspaceStore();
const localeStore = useLocaleStore();

const workspace = computed(() => workspaceStore.currentWorkspace);
const memoryList = computed(() => workspace.value?.memory || []);

const goalInput = ref('');
const isSavingGoal = ref(false);
const goalSaved = ref(false);
const searchQuery = ref('');
const showAddForm = ref(false);
const newNoteText = ref('');
const editingId = ref(null);
const editingText = ref('');

watch(() => workspace.value?.global_goal, (val) => {
  goalInput.value = val || '';
}, { immediate: true });

const filteredMemory = computed(() => {
  const q = searchQuery.value.trim().toLowerCase();
  if (!q) return memoryList.value;
  return memoryList.value.filter(
    (m) => `#${m.id}`.includes(q) || String(m.id) === q || (m.content || '').toLowerCase().includes(q)
  );
});

const saveGoal = async () => {
  if (!workspaceStore.currentWorkspaceId) return;
  isSavingGoal.value = true;
  try {
    const state = await memoryApi.setGlobalGoal(workspaceStore.currentWorkspaceId, goalInput.value);
    workspaceStore.applyFsMemoryState(state);
    goalSaved.value = true;
    setTimeout(() => { goalSaved.value = false; }, 1500);
  } finally {
    isSavingGoal.value = false;
  }
};

const handleAddNote = async () => {
  if (!workspaceStore.currentWorkspaceId || !newNoteText.value.trim()) return;
  await memoryApi.addMemoryItem(workspaceStore.currentWorkspaceId, newNoteText.value.trim());
  const state = await memoryApi.getMemoryState(workspaceStore.currentWorkspaceId);
  workspaceStore.applyFsMemoryState(state);
  newNoteText.value = '';
  showAddForm.value = false;
};

const startEdit = (item) => {
  editingId.value = item.id;
  editingText.value = item.content;
};

const saveEdit = async (memId) => {
  if (!workspaceStore.currentWorkspaceId || !editingText.value.trim()) return;
  await memoryApi.updateMemoryItem(workspaceStore.currentWorkspaceId, memId, editingText.value.trim());
  const state = await memoryApi.getMemoryState(workspaceStore.currentWorkspaceId);
  workspaceStore.applyFsMemoryState(state);
  editingId.value = null;
};

const handleDeleteNote = async (memId) => {
  if (!workspaceStore.currentWorkspaceId) return;
  await memoryApi.deleteMemoryItem(workspaceStore.currentWorkspaceId, memId);
  const state = await memoryApi.getMemoryState(workspaceStore.currentWorkspaceId);
  workspaceStore.applyFsMemoryState(state);
};

const handleClearAll = async () => {
  if (!workspaceStore.currentWorkspaceId) return;
  await memoryApi.clearAllMemory(workspaceStore.currentWorkspaceId);
  const state = await memoryApi.getMemoryState(workspaceStore.currentWorkspaceId);
  workspaceStore.applyFsMemoryState(state);
};
</script>
