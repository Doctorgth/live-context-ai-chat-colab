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