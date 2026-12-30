<template>
  <div class="flex flex-col gap-4 p-4 bg-surface/20 rounded-xl border border-borderLine/30">
    <div class="flex items-center gap-2 mb-1">
      <Database class="w-4 h-4 text-accent" />
      <h3 class="text-xs font-bold uppercase tracking-wider text-text">{{ localeStore.t('settings.contextInstructions') }}</h3>
    </div>

    <!-- System Prompt с пресетами (Google AI Studio style) -->
    <div class="flex flex-col gap-2">
      <div class="flex items-center justify-between ml-1">
        <label class="text-[11px] text-subtext/70 font-semibold">System Instructions</label>
        <span class="text-[9px] text-subtext/40 uppercase">{{ localeStore.t('settings.instructionAi') }}</span>
      </div>

      <!-- Выбор готового пресета и управление ими -->
      <div class="flex items-center gap-1.5">
        <select
          v-model="selectedPresetId"
          @change="onSelectPreset"
          class="flex-1 min-w-0 bg-crust border border-borderLine/50 rounded-lg px-2 py-1.5 text-[11px] text-text outline-none focus:border-accent/50 cursor-pointer"
        >
          <option value="">
            {{ localeStore.currentLang === 'ru' ? '— Свой промпт —' : '— Custom prompt —' }}
          </option>
          <option
            v-for="preset in presets"
            :key="preset.id"
            :value="preset.id"
          >
            {{ preset.name }}
          </option>
        </select>

        <!-- Кнопка сохранения текущего текста как нового пресета -->
        <button
          type="button"
          @click="openSavePreset"
          class="p-1.5 rounded-lg bg-crust hover:bg-accent/15 border border-borderLine/50 text-subtext hover:text-accent transition-colors flex-shrink-0"
          :title="localeStore.currentLang === 'ru' ? 'Сохранить текущий промпт как пресет' : 'Save current prompt as preset'"
        >
          <Plus class="w-3.5 h-3.5" />
        </button>

        <!-- Обновить выбранный пресет -->
        <button
          v-if="selectedPresetId && isSelectedPresetModified"
          type="button"
          @click="handleUpdatePreset"
          class="p-1.5 rounded-lg bg-accent/15 hover:bg-accent/25 border border-accent/40 text-accent transition-colors flex-shrink-0"
          :title="localeStore.currentLang === 'ru' ? 'Обновить выбранный пресет' : 'Update selected preset'"
        >
          <Save class="w-3.5 h-3.5" />
        </button>

        <!-- Удалить выбранный пресет -->
        <button
          v-if="selectedPresetId"
          type="button"
          @click="handleDeletePreset"
          class="p-1.5 rounded-lg bg-crust hover:bg-red-500/15 border border-borderLine/50 text-subtext hover:text-red-400 transition-colors flex-shrink-0"
          :title="localeStore.currentLang === 'ru' ? 'Удалить пресет' : 'Delete preset'"
        >
          <Trash2 class="w-3.5 h-3.5" />
        </button>
      </div>

      <!-- Мини-форма создания нового пресета -->
      <div
        v-if="showNewPresetForm"
        class="flex items-center gap-1.5 p-1.5 bg-crust/80 rounded-lg border border-accent/40"
      >
        <input
          v-model="newPresetName"
          @keydown.enter.prevent="handleCreatePreset"
          type="text"
          :placeholder="localeStore.currentLang === 'ru' ? 'Название пресета...' : 'Preset name...'"
          class="flex-1 min-w-0 bg-transparent px-1.5 py-1 text-[11px] text-text outline-none"
        />
        <button
          type="button"
          @click="showNewPresetForm = false"
          class="px-1.5 py-1 text-[10px] text-subtext hover:text-text"
        >
          {{ localeStore.t('chat.cancel') }}
        </button>
        <button
          type="button"
          @click="handleCreatePreset"
          :disabled="!newPresetName.trim()"
          class="px-2 py-1 rounded bg-accent text-crust text-[10px] font-bold disabled:opacity-40"
        >
          {{ localeStore.t('chat.save') }}
        </button>
      </div>

      <textarea
        v-model="draft.system_prompt"
        @input="e => settingsStore.updateField('system_prompt', e.target.value)"
        :placeholder="localeStore.t('settings.systemPromptPlaceholder')"
        class="w-full bg-crust border border-borderLine/50 rounded-lg px-3 py-2 text-xs text-text focus:border-accent/50 outline-none min-h-[110px] resize-y custom-scrollbar"
      ></textarea>

      <div v-if="presetBadge" class="text-[10px] text-emerald-500 px-1 font-medium">
        {{ presetBadge }}
      </div>
    </div>

    <!-- Always-on Message -->
    <div class="flex flex-col gap-2">
      <div class="flex items-center gap-1.5 ml-1">
        <Repeat class="w-3 h-3 text-accent/50" />
        <label class="text-[11px] text-subtext/60 font-semibold">{{ localeStore.t('settings.alwaysMsg') }}</label>
      </div>
      <input
        type="text"
        v-model="draft.always_append_message"
        @input="e => settingsStore.updateField('always_append_message', e.target.value)"
        :placeholder="localeStore.t('settings.alwaysMsgPlaceholder')"
        class="w-full bg-crust border border-borderLine/50 rounded-lg px-3 py-1.5 text-xs text-text focus:border-accent/50 outline-none"
      />
    </div>

    <!-- Временное исключение элементов из контекста -->
    <div class="flex flex-col gap-2.5 pt-3 border-t border-borderLine/10">
      <label class="flex items-center justify-between cursor-pointer group select-none">
        <div class="flex items-center gap-2">
          <MessageSquareOff class="w-3.5 h-3.5 text-subtext/40 group-hover:text-red-400 transition-colors" />
          <span class="text-[11px] text-subtext/80 font-medium">{{ localeStore.t('settings.noPinned') }}</span>
        </div>
        <input
          type="checkbox"
          :checked="draft.ignore_pinned_messages"
          @change="e => settingsStore.updateField('ignore_pinned_messages', e.target.checked)"
          class="w-3.5 h-3.5 rounded border-borderLine text-accent focus:ring-accent accent-accent cursor-pointer"
        />
      </label>

      <label class="flex items-center justify-between cursor-pointer group select-none">
        <div class="flex items-center gap-2">
          <MessageSquareOff class="w-3.5 h-3.5 text-subtext/40 group-hover:text-red-400 transition-colors" />
          <span class="text-[11px] text-subtext/80 font-medium">{{ localeStore.t('settings.noAi') }}</span>
        </div>
        <input
          type="checkbox"
          :checked="draft.ignore_ai_messages"
          @change="e => settingsStore.updateField('ignore_ai_messages', e.target.checked)"
          class="w-3.5 h-3.5 rounded border-borderLine text-accent focus:ring-accent accent-accent cursor-pointer"
        />
      </label>

      <label class="flex items-center justify-between cursor-pointer group select-none">
        <div class="flex items-center gap-2">
          <MessageSquareOff class="w-3.5 h-3.5 text-subtext/40 group-hover:text-red-400 transition-colors" />
          <span class="text-[11px] text-subtext/80 font-medium">{{ localeStore.t('settings.noUser') }}</span>
        </div>
        <input
          type="checkbox"
          :checked="draft.ignore_user_messages"
          @change="e => settingsStore.updateField('ignore_user_messages', e.target.checked)"
          class="w-3.5 h-3.5 rounded border-borderLine text-accent focus:ring-accent accent-accent cursor-pointer"
        />
      </label>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue';
import { Database, MessageSquareOff, Plus, Repeat, Save, Trash2 } from 'lucide-vue-next';
import { useSettingsStore } from '@/stores/settingsStore.js';
import { useWorkspaceStore } from '@/stores/workspaceStore.js';
import { useLocaleStore } from '@/stores/localeStore.js';
import * as configApi from '@/api/config.js';

const settingsStore = useSettingsStore();
const workspaceStore = useWorkspaceStore();
const localeStore = useLocaleStore();

const draft = computed(() => settingsStore.draftSettings);
const presets = computed(() => workspaceStore.systemPromptPresets || []);

const selectedPresetId = ref('');
const showNewPresetForm = ref(false);
const newPresetName = ref('');
const presetBadge = ref('');

const showBadge = (text) => {
  presetBadge.value = text;
  setTimeout(() => {
    if (presetBadge.value === text) presetBadge.value = '';
  }, 1800);
};

// Автоматически подсвечиваем подходящий пресет, если текст совпадает
watch(
  [() => draft.value?.system_prompt, presets],
  ([text, list]) => {
    if (!text) {
      selectedPresetId.value = '';
      return;
    }
    const match = (list || []).find((p) => p.content === text);
    if (match) {
      selectedPresetId.value = match.id;
    } else if (selectedPresetId.value && !(list || []).some((p) => p.id === selectedPresetId.value)) {
      selectedPresetId.value = '';
    }
  },
  { immediate: true }
);

const isSelectedPresetModified = computed(() => {
  if (!selectedPresetId.value) return false;
  const preset = presets.value.find((p) => p.id === selectedPresetId.value);
  return preset ? preset.content !== (draft.value?.system_prompt || '') : false;
});

const onSelectPreset = () => {
  if (!selectedPresetId.value) return;
  const preset = presets.value.find((p) => p.id === selectedPresetId.value);
  if (preset) {
    settingsStore.updateField('system_prompt', preset.content);
  }
};

const openSavePreset = () => {
  showNewPresetForm.value = !showNewPresetForm.value;
  newPresetName.value = '';
};

const handleCreatePreset = async () => {
  const name = newPresetName.value.trim();
  if (!name) return;
  const res = await configApi.createSystemPromptPreset(name, draft.value?.system_prompt || '');
  workspaceStore.systemPromptPresets = res.presets || [];
  selectedPresetId.value = res.preset?.id || '';
  showNewPresetForm.value = false;
  newPresetName.value = '';
  showBadge(localeStore.currentLang === 'ru' ? 'Пресет сохранён в config.json' : 'Preset saved to config.json');
};

const handleUpdatePreset = async () => {
  if (!selectedPresetId.value) return;
  const res = await configApi.updateSystemPromptPreset(selectedPresetId.value, {
    content: draft.value?.system_prompt || '',
  });
  workspaceStore.systemPromptPresets = res.presets || [];
  showBadge(localeStore.currentLang === 'ru' ? 'Пресет обновлён' : 'Preset updated');
};

const handleDeletePreset = async () => {
  if (!selectedPresetId.value) return;
  const res = await configApi.deleteSystemPromptPreset(selectedPresetId.value);
  workspaceStore.systemPromptPresets = res.presets || [];
  selectedPresetId.value = '';
  showBadge(localeStore.currentLang === 'ru' ? 'Пресет удалён' : 'Preset deleted');
};

onMounted(async () => {
  if (presets.value.length === 0) {
    await workspaceStore.fetchSystemPromptPresets();
  }
});
</script>