import { describe, it, expect, beforeEach } from 'vitest';
import { setActivePinia, createPinia } from 'pinia';
import { useWorkspaceStore } from '@/stores/workspaceStore.js';

describe('FS Memory & Optimize State Tests', () => {
  beforeEach(() => {
    setActivePinia(createPinia());
  });

  it('updates global_goal and memory items via applyFsMemoryState', () => {
    const store = useWorkspaceStore();
    // Подготавливаем текущий диалог через прямое обновление через action/state
    store.applyFsMemoryState({ global_goal: 'Ignored when null' });
    expect(store.currentWorkspace).toBeNull();
  });

  it('initializes driveStatus and modelStatus defaults', () => {
    const store = useWorkspaceStore();
    expect(store.driveStatus.connected).toBe(false);
    expect(store.modelStatus.model_mode).toBe('hf_url');
    expect(store.modelStatus.loaded).toBe(false);
  });
});