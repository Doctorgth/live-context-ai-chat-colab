import { describe, it, expect, beforeEach, vi } from 'vitest';
import { mount } from '@vue/test-utils';
import { createPinia, setActivePinia } from 'pinia';

vi.mock('axios', () => ({
  default: {
    create: () => ({
      get: vi.fn().mockResolvedValue({ data: {} }),
      post: vi.fn().mockResolvedValue({ data: {} }),
      put: vi.fn().mockResolvedValue({ data: {} }),
      delete: vi.fn().mockResolvedValue({ data: {} }),
      interceptors: { response: { use: vi.fn() } }
    }),
    get: vi.fn().mockResolvedValue({ data: null }),
    post: vi.fn().mockResolvedValue({ data: { status: 'ok' } }),
    delete: vi.fn().mockResolvedValue({ data: { status: 'ok' } })
  }
}));

vi.mock('@/api/config.js', () => ({
  getPromptsConfig: vi.fn().mockResolvedValue({
    default_system_prompt: '',
    memory_system_prompt: '',
    optimize_system_prompt: ''
  }),
  updatePromptsConfig: vi.fn().mockResolvedValue({}),
  resetPromptsConfig: vi.fn().mockResolvedValue({}),
  getSystemPromptPresets: vi.fn().mockResolvedValue({ presets: [] }),
  createSystemPromptPreset: vi.fn().mockResolvedValue({ preset: { id: 'p1', name: 'Test', content: 'Hi' }, presets: [] }),
  updateSystemPromptPreset: vi.fn().mockResolvedValue({ presets: [] }),
  deleteSystemPromptPreset: vi.fn().mockResolvedValue({ presets: [] })
}));
import TokenEstimator from '@/components/chat/TokenEstimator.vue';
import MessageItem from '@/components/chat/MessageItem.vue';
import FsModesSettings from '@/components/settings/FsModesSettings.vue';
import ContextSettings from '@/components/settings/ContextSettings.vue';
import { useWorkspaceStore } from '@/stores/workspaceStore.js';
import { useSettingsStore } from '@/stores/settingsStore.js';
import { useLocaleStore } from '@/stores/localeStore.js';

describe('UI Components', () => {
  beforeEach(() => {
    setActivePinia(createPinia());
    const localeStore = useLocaleStore();
    localeStore.currentLang = 'ru';
  });

  it('TokenEstimator renders total tokens count correctly', () => {
    const workspace = {
      id: 'ws-1',
      name: 'Test Project',
      system_prompt: 'Test prompt'
    };

    const wrapper = mount(TokenEstimator, {
      props: { workspace }
    });

    expect(wrapper.text()).toContain('tokens');
  });

  it('FsModesSettings uses tooltips instead of inline paragraphs and renders auto_interpret_fs', () => {
    const settingsStore = useSettingsStore();
    settingsStore.initDraft({
      name: 'Test',
      memory_enabled: true,
      optimize_enabled: true,
      auto_interpret_fs: true
    });

    const wrapper = mount(FsModesSettings);
    // Не должно быть обычных параграфов <p> с описаниями под галочками
    expect(wrapper.findAll('p').length).toBe(0);
    // Должны быть 3 чекбокса (Память, Оптимизация, Автоматическая интерпретация)
    expect(wrapper.findAll('input[type="checkbox"]').length).toBe(3);
    // Нет двойного нативного title — только кастомные всплывающие подсказки
    expect(wrapper.findAll('label[title]').length).toBe(0);
    expect(wrapper.findAll('.group-hover\\:opacity-100').length).toBe(3);
  });

  it('MessageItem hides FS tags and shows compact summary when auto_interpret_fs is enabled', () => {
    const wsStore = useWorkspaceStore();
    wsStore.workspaces = [{ id: 'ws-1', name: 'Test' }];
    wsStore.currentWorkspaceId = 'ws-1';
    wsStore.applyFsMemoryState({});
    // Эмулируем активный диалог с auto_interpret_fs = true
    const msg = {
      id: 10,
      role: 'assistant',
      content: 'Видимый текст.\n<fs_goal>Скрытая цель</fs_goal>\n<fs_memory action="add">Скрытая заметка</fs_memory>\n<custom_tag>Оставить</custom_tag>',
      is_important: false,
      fs_events: [
        { tag: 'fs_goal', action: 'set', success: true, message: 'Глобальная цель обновлена' },
        { tag: 'fs_memory', action: 'add', success: true, memory_id: 1, message: 'Добавлена запись #1' },
        { tag: 'fs_delete_message', action: 'delete', success: true, message_id: 2, message: 'Удалено сообщение #2' }
      ]
    };

    const wrapper = mount(MessageItem, { props: { message: msg } });
    expect(wrapper.text()).toContain('Видимый текст.');
    expect(wrapper.text()).not.toContain('Скрытая цель');
    expect(wrapper.text()).not.toContain('Скрытая заметка');
    expect(wrapper.text()).toContain('<custom_tag>Оставить</custom_tag>');
    // Компактная строка-сводка
    expect(wrapper.text()).toContain('обновила цель');
    expect(wrapper.text()).toContain('добавила в память: 1');
    expect(wrapper.text()).toContain('удалила сообщений: 1');
  });

  it('MessageItem shows raw FS tags and manual execute option when auto_interpret_fs is false', async () => {
    const wsStore = useWorkspaceStore();
    // Подставляем currentWorkspace с auto_interpret_fs = false через прямой fetch mock
    const msg = {
      id: 11,
      role: 'assistant',
      content: 'Ответ.\n<fs_goal>Видимая цель</fs_goal>',
      is_important: false,
      fs_events: []
    };

    // Мокаем currentWorkspace через create/update store state
    wsStore.applyFsMemoryState({});
    const origGet = Object.getOwnPropertyDescriptor(wsStore, 'currentWorkspace');
    Object.defineProperty(wsStore, 'currentWorkspace', {
      configurable: true,
      get: () => ({ id: 'ws-1', auto_interpret_fs: false })
    });

    const wrapper = mount(MessageItem, { props: { message: msg } });
    expect(wrapper.text()).toContain('Видимая цель');
    expect(wrapper.text()).toContain('<fs_goal>');

    // Открываем меню троеточия — должен быть пункт «Выполнить FS теги»
    const menuBtn = wrapper.find('.message-more-menu button');
    await menuBtn.trigger('click');
    expect(wrapper.text()).toContain('Выполнить FS теги');

    if (origGet) {
      Object.defineProperty(wsStore, 'currentWorkspace', origGet);
    }
  });

  it('ContextSettings allows choosing a saved system prompt preset', async () => {
    const wsStore = useWorkspaceStore();
    const settingsStore = useSettingsStore();
    wsStore.systemPromptPresets = [
      { id: 'p-1', name: 'Код-ревью', content: 'Проверяй код строго.' }
    ];
    settingsStore.initDraft({ name: 'Test', system_prompt: '' });

    const wrapper = mount(ContextSettings);
    const select = wrapper.find('select');
    await select.setValue('p-1');
    expect(settingsStore.draftSettings.system_prompt).toBe('Проверяй код строго.');
    expect(settingsStore.isDirty).toBe(true);
  });

  it('MessageItem collapses closing-only </think> reasoning by default and expands on click', async () => {
    const msg = {
      id: 20,
      role: 'assistant',
      content: 'This is a casual greeting in Russian.\n</think>\n\nЗдарова! Готов к делу.',
      is_important: false,
      fs_events: []
    };

    const wrapper = mount(MessageItem, { props: { message: msg } });
    expect(wrapper.text()).toContain('Размышления');
    expect(wrapper.text()).toContain('Здарова! Готов к делу.');

    const toggleBtn = wrapper.find('button');
    const thinkingContainer = wrapper.find('.max-h-80');
    expect(thinkingContainer.attributes('style')).toContain('display: none');

    await toggleBtn.trigger('click');
    expect(thinkingContainer.text()).toContain('This is a casual greeting in Russian.');
    expect(thinkingContainer.attributes('style') || '').not.toContain('display: none');
  });

  it('MessageItem shows streaming animation under text while generating', () => {
    const msg = {
      id: 21,
      role: 'assistant',
      content: 'Частичный ответ',
      is_important: false,
      fs_events: []
    };
    const wrapper = mount(MessageItem, { props: { message: msg, isLast: true, isStreaming: true } });
    expect(wrapper.text()).toContain('Генерация продолжается...');
    expect(wrapper.find('.message-more-menu').exists()).toBe(false);
    expect(wrapper.find('textarea').exists()).toBe(false);
  });
});