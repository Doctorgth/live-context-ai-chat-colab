import { describe, it, expect, beforeEach, vi } from 'vitest';
import { setActivePinia, createPinia } from 'pinia';
import { useThemeStore } from '@/stores/themeStore.js';

// Перехватываем HTTP-запросы axios в тестах, возвращая безопасные дефолты
vi.mock('axios', () => ({
  default: {
    get: vi.fn().mockResolvedValue({ data: null }),
    post: vi.fn().mockResolvedValue({ data: { status: 'ok' } }),
    delete: vi.fn().mockResolvedValue({ data: { status: 'ok' } })
  }
}));

describe('themeStore', () => {
  beforeEach(() => {
    setActivePinia(createPinia());
  });

  it('converts hex to rgb string correctly', () => {
    const store = useThemeStore();
    expect(store.hexToRgbString('#ffffff')).toBe('255 255 255');
    expect(store.hexToRgbString('#000000')).toBe('0 0 0');
  });

  it('converts rgb string to hex correctly', () => {
    const store = useThemeStore();
    expect(store.rgbStringToHex('255 255 255')).toBe('#ffffff');
    expect(store.rgbStringToHex('0 0 0')).toBe('#000000');
  });

  it('defaults to light theme and uses purple custom palette', () => {
    localStorage.clear();
    setActivePinia(createPinia());
    const store = useThemeStore();
    expect(store.currentTheme).toBe('light');
    expect(store.customTheme.colors.accent).toBe('168 85 247');
  });

  it('cycles theme on toggleTheme', () => {
    const store = useThemeStore();
    store.currentTheme = 'light';

    store.toggleTheme();
    expect(store.currentTheme).toBe('dark');

    store.toggleTheme();
    expect(store.currentTheme).toBe('custom');

    store.toggleTheme();
    expect(store.currentTheme).toBe('light');
  });
});