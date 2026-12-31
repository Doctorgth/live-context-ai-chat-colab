import { describe, it, expect, beforeEach } from 'vitest';
import { setActivePinia, createPinia } from 'pinia';
import { useSettingsStore } from '@/stores/settingsStore.js';

describe('settingsStore', () => {
  beforeEach(() => {
    setActivePinia(createPinia());
  });

  it('initializes draft and detects dirty changes for Colab dialog settings', () => {
    const store = useSettingsStore();
    const workspace = {
      name: 'Original Dialog',
      context_depth: 10,
      memory_enabled: false,
      optimize_enabled: false,
    };

    store.initDraft(workspace);
    expect(store.isDirty).toBe(false);
    expect(store.draftSettings.auto_interpret_fs).toBe(true);
    expect(store.draftSettings.max_output_tokens).toBe(65536);
    expect(store.draftSettings.repeat_penalty).toBe(1.0);
    expect(store.draftSettings.top_k).toBe(20);
    expect(store.draftSettings.min_p).toBe(0.0);
    expect(store.draftSettings.presence_penalty).toBe(1.5);
    expect(store.draftSettings.thinking_level).toBe('auto');

    store.updateField('name', 'Modified Dialog');
    expect(store.isDirty).toBe(true);

    store.updateField('memory_enabled', true);
    store.updateField('auto_interpret_fs', false);
    expect(store.draftSettings.memory_enabled).toBe(true);
    expect(store.draftSettings.auto_interpret_fs).toBe(false);

    store.rollbackDraft();
    expect(store.draftSettings.name).toBe('Original Dialog');
    expect(store.draftSettings.memory_enabled).toBe(false);
    expect(store.draftSettings.auto_interpret_fs).toBe(true);
    expect(store.isDirty).toBe(false);
  });
});