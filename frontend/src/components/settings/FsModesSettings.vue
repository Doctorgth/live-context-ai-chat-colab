<template>
  <div class="flex flex-col gap-3 p-4 bg-surface/20 rounded-xl border border-borderLine/30">
    <div class="flex items-center gap-2">
      <BrainCircuit class="w-4 h-4 text-accent" />
      <h3 class="text-xs font-bold uppercase tracking-wider text-text">{{ localeStore.t('settings.fsModesTitle') }}</h3>
    </div>

    <!-- Галочка 1: Память -->
    <div class="relative group p-2.5 bg-crust/40 rounded-lg border border-borderLine/20">
      <label
        class="flex items-center justify-between gap-2 cursor-pointer select-none"
      >
        <div class="flex items-center gap-1.5 min-w-0">
          <span class="text-xs font-bold text-text leading-tight">{{ localeStore.t('settings.memoryModeLabel') }}</span>
          <HelpCircle class="w-3.5 h-3.5 text-subtext/50 group-hover:text-accent transition-colors flex-shrink-0" />
        </div>
        <input
          type="checkbox"
          :checked="draft.memory_enabled"
          @change="e => settingsStore.updateField('memory_enabled', e.target.checked)"
          class="w-4 h-4 accent-accent rounded cursor-pointer flex-shrink-0"
        />
      </label>
      <div
        class="pointer-events-none opacity-0 group-hover:opacity-100 transition-opacity duration-150 absolute left-0 right-0 bottom-full mb-1.5 p-2.5 rounded-lg bg-mantle border border-borderLine/70 shadow-2xl text-[10px] leading-snug text-text z-50"
      >
        {{ localeStore.t('settings.memoryModeHelp') }}
      </div>
    </div>

    <!-- Галочка 2: Оптимизация диалога -->
    <div class="relative group p-2.5 bg-crust/40 rounded-lg border border-borderLine/20">
      <label
        class="flex items-center justify-between gap-2 cursor-pointer select-none"
      >
        <div class="flex items-center gap-1.5 min-w-0">
          <span class="text-xs font-bold text-text leading-tight">{{ localeStore.t('settings.optimizeModeLabel') }}</span>
          <HelpCircle class="w-3.5 h-3.5 text-subtext/50 group-hover:text-accent transition-colors flex-shrink-0" />
        </div>
        <input
          type="checkbox"
          :checked="draft.optimize_enabled"
          @change="e => settingsStore.updateField('optimize_enabled', e.target.checked)"
          class="w-4 h-4 accent-accent rounded cursor-pointer flex-shrink-0"
        />
      </label>
      <div
        class="pointer-events-none opacity-0 group-hover:opacity-100 transition-opacity duration-150 absolute left-0 right-0 bottom-full mb-1.5 p-2.5 rounded-lg bg-mantle border border-borderLine/70 shadow-2xl text-[10px] leading-snug text-text z-50"
      >
        {{ localeStore.t('settings.optimizeModeHelp') }}
      </div>
    </div>

    <!-- Галочка 3: Автоматическая интерпретация FS-тегов -->
    <div class="relative group p-2.5 bg-crust/40 rounded-lg border border-borderLine/20">
      <label
        class="flex items-center justify-between gap-2 cursor-pointer select-none"
      >
        <div class="flex items-center gap-1.5 min-w-0">
          <span class="text-xs font-bold text-text leading-tight">{{ localeStore.t('settings.autoInterpretLabel') }}</span>
          <HelpCircle class="w-3.5 h-3.5 text-subtext/50 group-hover:text-accent transition-colors flex-shrink-0" />
        </div>
        <input
          type="checkbox"
          :checked="draft.auto_interpret_fs !== false"
          @change="e => settingsStore.updateField('auto_interpret_fs', e.target.checked)"
          class="w-4 h-4 accent-accent rounded cursor-pointer flex-shrink-0"
        />
      </label>
      <div
        class="pointer-events-none opacity-0 group-hover:opacity-100 transition-opacity duration-150 absolute left-0 right-0 bottom-full mb-1.5 p-2.5 rounded-lg bg-mantle border border-borderLine/70 shadow-2xl text-[10px] leading-snug text-text z-50"
      >
        {{ localeStore.t('settings.autoInterpretHelp') }}
      </div>
    </div>

    <!-- Редактирование базовых FS-промптов -->
    <div class="border-t border-borderLine/10 pt-2">
      <button
        @click="showPrompts = !showPrompts"
        class="flex items-center justify-between w-full text-[11px] font-semibold text-subtext hover:text-accent transition-colors py-1"
      >
        <span>{{ localeStore.t('settings.editFsPrompts') }}</span>
        <ChevronDown class="w-3.5 h-3.5 transition-transform" :class="{ 'rotate-180': showPrompts }" />
      </button>

      <div v-if="showPrompts" class="flex flex-col gap-3 mt-2 animate-in fade-in duration-150">
        <div class="flex flex-col gap-1">
          <label class="text-[10px] text-subtext/70 font-semibold">FS-Memory Prompt</label>
          <textarea
            v-model="memPrompt"
            rows="5"
            class="w-full bg-crust border border-borderLine/50 rounded-lg p-2 text-[11px] font-mono text-text outline-none focus:border-accent/50 resize-y custom-scrollbar"
          ></textarea>
        </div>

        <div class="flex flex-col gap-1">
          <label class="text-[10px] text-subtext/70 font-semibold">FS-Optimize Prompt</label>
          <textarea
            v-model="optPrompt"
            rows="5"
            class="w-full bg-crust border border-borderLine/50 rounded-lg p-2 text-[11px] font-mono text-text outline-none focus:border-accent/50 resize-y custom-scrollbar"
          ></textarea>
        </div>

        <div class="flex gap-2">
          <button
            @click="handleResetPrompts"
            class="flex-1 py-1.5 text-[10px] font-semibold border border-borderLine/50 rounded-lg text-subtext hover:bg-surface transition-colors"
          >
            {{ localeStore.t('settings.reset') }}
          </button>
          <button
            @click="handleSavePrompts"
            class="flex-1 py-1.5 text-[10px] font-bold bg-accent text-crust rounded-lg hover:opacity-90 transition-all"
          >
            {{ savedBadge ? '✓' : localeStore.t('settings.save') }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue';
import { BrainCircuit, ChevronDown, HelpCircle } from 'lucide-vue-next';
import { useSettingsStore } from '@/stores/settingsStore.js';
import { useWorkspaceStore } from '@/stores/workspaceStore.js';
import { useLocaleStore } from '@/stores/localeStore.js';
import * as configApi from '@/api/config.js';

const settingsStore = useSettingsStore();
const workspaceStore = useWorkspaceStore();
const localeStore = useLocaleStore();

const draft = computed(() => settingsStore.draftSettings);
const showPrompts = ref(false);
const memPrompt = ref('');
const optPrompt = ref('');
const savedBadge = ref(false);

watch(() => workspaceStore.promptsConfig, (cfg) => {
  if (cfg) {
    memPrompt.value = cfg.memory_system_prompt || '';
    optPrompt.value = cfg.optimize_system_prompt || '';
  }
}, { immediate: true });

onMounted(async () => {
  await workspaceStore.fetchPromptsConfig();
});

const handleSavePrompts = async () => {
  workspaceStore.promptsConfig = await configApi.updatePromptsConfig({
    memory_system_prompt: memPrompt.value,
    optimize_system_prompt: optPrompt.value,
  });
  savedBadge.value = true;
  setTimeout(() => { savedBadge.value = false; }, 1500);
};

const handleResetPrompts = async () => {
  workspaceStore.promptsConfig = await configApi.resetPromptsConfig();
};
</script>
