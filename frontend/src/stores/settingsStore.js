import { defineStore } from 'pinia';
import { ref } from 'vue';

export const useSettingsStore = defineStore('settings', () => {
  const draftSettings = ref({});
  const isDirty = ref(false);
  const lastExplorerPath = ref('');
  let originalSettingsCache = null;

  function initDraft(workspace) {
    if (!workspace) {
      draftSettings.value = {};
      originalSettingsCache = null;
      isDirty.value = false;
      return;
    }

    originalSettingsCache = {
      name: workspace.name || '',
      system_prompt: workspace.system_prompt || '',
      always_append_message: workspace.always_append_message || '',
      context_depth: workspace.context_depth ?? 10,
      max_output_tokens: workspace.max_output_tokens ?? 65536,
      temperature: workspace.temperature ?? 0.7,
      top_p: workspace.top_p ?? 0.95,
      top_k: workspace.top_k ?? 20,
      min_p: workspace.min_p ?? 0.0,
      presence_penalty: workspace.presence_penalty ?? 1.5,
      repeat_penalty: workspace.repeat_penalty ?? 1.0,
      thinking_level: workspace.thinking_level || 'auto',
      memory_enabled: workspace.memory_enabled ?? false,
      optimize_enabled: workspace.optimize_enabled ?? false,
      auto_interpret_fs: workspace.auto_interpret_fs ?? true,
      ignore_pinned_messages: workspace.ignore_pinned_messages ?? false,
      ignore_user_messages: workspace.ignore_user_messages ?? false,
      ignore_ai_messages: workspace.ignore_ai_messages ?? false,
    };

    draftSettings.value = JSON.parse(JSON.stringify(originalSettingsCache));
    isDirty.value = false;
  }

  function updateField(field, value) {
    draftSettings.value[field] = value;
    checkIfDirty();
  }

  function checkIfDirty() {
    if (!originalSettingsCache) return;
    const keys = Object.keys(originalSettingsCache);
    for (const key of keys) {
      if (originalSettingsCache[key] !== draftSettings.value[key]) {
        isDirty.value = true;
        return;
      }
    }
    isDirty.value = false;
  }

  function rollbackDraft() {
    if (originalSettingsCache) {
      draftSettings.value = JSON.parse(JSON.stringify(originalSettingsCache));
      isDirty.value = false;
    }
  }

  return {
    draftSettings,
    isDirty,
    lastExplorerPath,
    initDraft,
    updateField,
    rollbackDraft,
  };
});