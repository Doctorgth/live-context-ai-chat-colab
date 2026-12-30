import { describe, it, expect, beforeEach } from 'vitest';
import { setActivePinia, createPinia } from 'pinia';
import { useLocaleStore } from '@/stores/localeStore.js';

describe('localeStore', () => {
  beforeEach(() => {
    setActivePinia(createPinia());
  });

  it('translates nested keys correctly', () => {
    const store = useLocaleStore();
    const translated = store.t('header.renameProject');
    expect(translated).not.toBe('header.renameProject');
  });

  it('toggles language between ru and en', () => {
    const store = useLocaleStore();
    const initialLang = store.currentLang;

    store.toggleLang();
    expect(store.currentLang).not.toBe(initialLang);

    store.toggleLang();
    expect(store.currentLang).toBe(initialLang);
  });
});