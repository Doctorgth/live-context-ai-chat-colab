import { defineStore } from 'pinia';
import { ref, watch } from 'vue';
import axios from 'axios';

export const DEFAULT_PURPLE_COLORS = {
  base: '22 16 38',
  mantle: '30 22 52',
  crust: '16 11 29',
  text: '243 238 255',
  subtext: '185 168 220',
  accent: '168 85 247',
  surface: '45 34 74',
  border: '76 58 118',
  'code-bg': '14 9 26'
};

export const useThemeStore = defineStore('theme', () => {
  // Тема по умолчанию — белая (light). Сохраняется в конфиге бэкенда и localStorage.
  const currentTheme = ref(localStorage.getItem('app-theme') || 'light');
  const isThemeModalOpen = ref(false);

  // Кэш-брейкер для обхода кэширования браузером фоновой картинки
  const bgTimestamp = ref(Date.now());

  // Локальный кэш сохраненной на сервере темы
  const savedCustomTheme = ref(null);

  // Функция безопасного восстановления темы из localStorage
  const getInitialCustomTheme = () => {
    const local = localStorage.getItem('custom-theme-config');
    if (local) {
      try {
        const parsed = JSON.parse(local);
        return {
          active_theme: 'light',
          color_scheme: 'dark',
          ...parsed,
          colors: {
            ...DEFAULT_PURPLE_COLORS,
            ...(parsed.colors || {})
          }
        };
      } catch (e) {}
    }
    return {
      active_theme: 'light',
      color_scheme: 'dark',
      colors: { ...DEFAULT_PURPLE_COLORS },
      background_image: '',
      sidebar_blur: 0,
      sidebar_opacity: 1.0,
      bg_contrast: 0,
      chat_bg_enabled: false,
      chat_bg_opacity: 0.5,
      message_bg_enabled: false,
      message_bg_opacity: 0.5
    };
  };

  // Конфигурация кастомной темы (инициализируется мгновенно и синхронно)
  const customTheme = ref(getInitialCustomTheme());

  // Загрузка кастомной темы и активной темы с бэкенда
  const fetchCustomTheme = async () => {
    try {
      const response = await axios.get('/api/theme');
      if (response.data) {
        bgTimestamp.value = Date.now();

        const merged = {
          ...customTheme.value,
          ...response.data,
          colors: {
            ...DEFAULT_PURPLE_COLORS,
            ...(response.data.colors || {})
          }
        };
        if (response.data.active_theme && ['light', 'dark', 'custom'].includes(response.data.active_theme)) {
          currentTheme.value = response.data.active_theme;
        }
        savedCustomTheme.value = JSON.parse(JSON.stringify(merged));
        customTheme.value = JSON.parse(JSON.stringify(merged));
        localStorage.setItem('custom-theme-config', JSON.stringify(merged));
        applyTheme();
      }
    } catch (err) {
      console.error('[ThemeStore] Ошибка загрузки кастомной темы:', err);
    }
  };

  // Сохранение кастомной темы и активной темы на бэкенд
  const saveCustomTheme = async (newTheme) => {
    const payload = {
      ...newTheme,
      active_theme: newTheme.active_theme || currentTheme.value
    };
    try {
      await axios.post('/api/theme', payload);
      savedCustomTheme.value = JSON.parse(JSON.stringify(payload));
      customTheme.value = JSON.parse(JSON.stringify(payload));
      localStorage.setItem('custom-theme-config', JSON.stringify(payload));
      applyTheme();
    } catch (err) {
      console.error('[ThemeStore] Ошибка сохранения кастомной темы:', err);
    }
  };

  // Загрузка фонового изображения на сервер
  const uploadBackgroundFile = async (file) => {
    const formData = new FormData();
    formData.append('file', file);
    try {
      const response = await axios.post('/api/theme/background', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      if (response.data && response.data.background_image) {
        bgTimestamp.value = Date.now(); // Обновляем кэш-брейкер
        customTheme.value.background_image = response.data.background_image;
        if (savedCustomTheme.value) {
          savedCustomTheme.value.background_image = response.data.background_image;
        }
        localStorage.setItem('custom-theme-config', JSON.stringify(customTheme.value));
        applyTheme();
        return response.data.background_image;
      }
    } catch (err) {
      console.error('[ThemeStore] Ошибка загрузки файла фона:', err);
    }
  };

  // Удаление фонового изображения с сервера
  const deleteBackgroundFile = async () => {
    try {
      await axios.delete('/api/theme/background');
      customTheme.value.background_image = '';
      if (savedCustomTheme.value) {
        savedCustomTheme.value.background_image = '';
      }
      localStorage.setItem('custom-theme-config', JSON.stringify(customTheme.value));
      applyTheme();
    } catch (err) {
      console.error('[ThemeStore] Ошибка удаления файла фона:', err);
    }
  };

  // Метод конвертации цвета HEX -> RGB (три числа через пробел для Tailwind)
  const hexToRgbString = (hex) => {
    const r = parseInt(hex.slice(1, 3), 16);
    const g = parseInt(hex.slice(3, 5), 16);
    const b = parseInt(hex.slice(5, 7), 16);
    return `${r} ${g} ${b}`;
  };

  // Метод конвертации цвета RGB -> HEX для input type="color"
  const rgbStringToHex = (rgbStr) => {
    if (!rgbStr) return '#000000';
    const parts = rgbStr.split(/\s+/).map(Number);
    if (parts.length !== 3) return '#000000';
    const r = parts[0].toString(16).padStart(2, '0');
    const g = parts[1].toString(16).padStart(2, '0');
    const b = parts[2].toString(16).padStart(2, '0');
    return `#${r}${g}${b}`;
  };

  // Синхронизация переменных синтаксиса Markdown на основе color-scheme
  const applyMarkdownSyntax = (scheme) => {
    if (scheme === 'light') {
      document.documentElement.style.setProperty('--syntax-keyword', '#d73a49');
      document.documentElement.style.setProperty('--syntax-string', '#22863a');
      document.documentElement.style.setProperty('--syntax-comment', '#6a737d');
      document.documentElement.style.setProperty('--syntax-variable', '#e36209');
      document.documentElement.style.setProperty('--syntax-function', '#6f42c1');

      // Изолированные переменные для светлого рендеринга кода внутри рамки
      document.documentElement.style.setProperty('--custom-code-bg', '#f6f8fa');
      document.documentElement.style.setProperty('--custom-code-text', '#24292e');
      document.documentElement.style.setProperty('--custom-code-border', '#e1e4e8');
    } else {
      document.documentElement.style.setProperty('--syntax-keyword', '#ff7b72');
      document.documentElement.style.setProperty('--syntax-string', '#7ee787');
      document.documentElement.style.setProperty('--syntax-comment', '#8b949e');
      document.documentElement.style.setProperty('--syntax-variable', '#ffa657');
      document.documentElement.style.setProperty('--syntax-function', '#d2a8ff');

      // Возвращаем цвета кода к глобальной кастомной палитре пользователя
      document.documentElement.style.setProperty('--custom-code-bg', 'rgb(var(--color-code-bg))');
      document.documentElement.style.setProperty('--custom-code-text', 'rgb(var(--color-text))');
      document.documentElement.style.setProperty('--custom-code-border', 'rgb(var(--color-border))');
    }
  };

  // Применить тему к DOM
  const applyTheme = () => {
    if (currentTheme.value === 'custom') {
      const colors = customTheme.value.colors;
      Object.keys(colors).forEach((key) => {
        document.documentElement.style.setProperty(`--color-${key}`, colors[key]);
      });
      document.documentElement.style.colorScheme = customTheme.value.color_scheme;
      applyMarkdownSyntax(customTheme.value.color_scheme);

      // Применяем настройки фона с обходом кэша через ?t=
      if (customTheme.value.background_image) {
        document.documentElement.style.setProperty('--custom-bg-image', `url(${customTheme.value.background_image}?t=${bgTimestamp.value})`);
        document.documentElement.classList.add('has-bg');
      } else {
        document.documentElement.style.removeProperty('--custom-bg-image');
        document.documentElement.classList.remove('has-bg');
      }

      // Наложение маски контрастности (белой для светлой, черной для темной темы)
      const overlayColor = customTheme.value.color_scheme === 'light' ? '255 255 255' : '0 0 0';
      document.documentElement.style.setProperty('--custom-bg-overlay-color', `rgb(${overlayColor})`);
      document.documentElement.style.setProperty('--custom-bg-contrast', (customTheme.value.bg_contrast || 0) / 100);

      // Настройки сайдбаров
      document.documentElement.style.setProperty('--sidebar-blur', `${customTheme.value.sidebar_blur || 0}px`);
      document.documentElement.style.setProperty('--sidebar-opacity', customTheme.value.sidebar_opacity !== undefined ? customTheme.value.sidebar_opacity : 1.0);

      // Настройки подложек
      const chatBgOpacityVal = customTheme.value.chat_bg_enabled ? (customTheme.value.chat_bg_opacity !== undefined ? customTheme.value.chat_bg_opacity : 0.5) : 0;
      const messageBgOpacityVal = customTheme.value.message_bg_enabled ? (customTheme.value.message_bg_opacity !== undefined ? customTheme.value.message_bg_opacity : 0.5) : 0;
      document.documentElement.style.setProperty('--chat-bg-opacity', chatBgOpacityVal);
      document.documentElement.style.setProperty('--message-bg-opacity', messageBgOpacityVal);
      const chatOverlayColor = customTheme.value.color_scheme === 'light' ? '255, 255, 255' : '0, 0, 0';
      document.documentElement.style.setProperty('--chat-overlay-color', chatOverlayColor);
    } else {
      // Сбрасываем инлайновые стили при переключении на стандартные темы
      const colorKeys = ['base', 'mantle', 'crust', 'text', 'subtext', 'accent', 'surface', 'border', 'code-bg'];
      colorKeys.forEach((key) => {
        document.documentElement.style.removeProperty(`--color-${key}`);
      });
      const syntaxKeys = ['keyword', 'string', 'comment', 'variable', 'function'];
      syntaxKeys.forEach((key) => {
        document.documentElement.style.removeProperty(`--syntax-${key}`);
      });
      const customKeys = ['custom-code-bg', 'custom-code-text', 'custom-code-border'];
      customKeys.forEach((key) => {
        document.documentElement.style.removeProperty(`--${key}`);
      });
      document.documentElement.style.removeProperty('color-scheme');

      // Сбрасываем переменные фона и сайдбаров
      document.documentElement.style.removeProperty('--custom-bg-image');
      document.documentElement.style.removeProperty('--custom-bg-overlay-color');
      document.documentElement.style.removeProperty('--custom-bg-contrast');
      document.documentElement.style.removeProperty('--sidebar-blur');
      document.documentElement.style.removeProperty('--sidebar-opacity');
      document.documentElement.style.removeProperty('--chat-bg-opacity');
      document.documentElement.style.removeProperty('--message-bg-opacity');
      document.documentElement.style.removeProperty('--chat-overlay-color');
      document.documentElement.classList.remove('has-bg');
    }
  };

  // Временное применение стилей для предпросмотра
  const previewTheme = (tempTheme) => {
    customTheme.value = JSON.parse(JSON.stringify(tempTheme)); // Фиксируем изменения в сессии
    if (currentTheme.value !== 'custom') {
      currentTheme.value = 'custom';
    }
    const colors = tempTheme.colors;
    Object.keys(colors).forEach((key) => {
      document.documentElement.style.setProperty(`--color-${key}`, colors[key]);
    });
    document.documentElement.style.colorScheme = tempTheme.color_scheme;
    applyMarkdownSyntax(tempTheme.color_scheme);

    // Применяем временные настройки фона с обходом кэша
    if (tempTheme.background_image) {
      document.documentElement.style.setProperty('--custom-bg-image', `url(${tempTheme.background_image}?t=${bgTimestamp.value})`);
      document.documentElement.classList.add('has-bg');
    } else {
      document.documentElement.style.removeProperty('--custom-bg-image');
      document.documentElement.classList.remove('has-bg');
    }

    const overlayColor = tempTheme.color_scheme === 'light' ? '255 255 255' : '0 0 0';
    document.documentElement.style.setProperty('--custom-bg-overlay-color', `rgb(${overlayColor})`);
    document.documentElement.style.setProperty('--custom-bg-contrast', (tempTheme.bg_contrast || 0) / 100);

    document.documentElement.style.setProperty('--sidebar-blur', `${tempTheme.sidebar_blur || 0}px`);
    document.documentElement.style.setProperty('--sidebar-opacity', tempTheme.sidebar_opacity !== undefined ? tempTheme.sidebar_opacity : 1.0);

    const chatBgOpacityVal = tempTheme.chat_bg_enabled ? (tempTheme.chat_bg_opacity !== undefined ? tempTheme.chat_bg_opacity : 0.5) : 0;
    const messageBgOpacityVal = tempTheme.message_bg_enabled ? (tempTheme.message_bg_opacity !== undefined ? tempTheme.message_bg_opacity : 0.5) : 0;
    document.documentElement.style.setProperty('--chat-bg-opacity', chatBgOpacityVal);
    document.documentElement.style.setProperty('--message-bg-opacity', messageBgOpacityVal);
    document.documentElement.style.setProperty('--chat-overlay-color', tempTheme.color_scheme === 'light' ? '255, 255, 255' : '0, 0, 0');
  };

  // Возврат предпросмотра к последнему сохраненному состоянию
  const revertPreview = () => {
    if (savedCustomTheme.value) {
      customTheme.value = JSON.parse(JSON.stringify(savedCustomTheme.value));
      applyTheme();
    }
  };

  // Циклическое переключение: light -> dark -> custom -> light (с сохранением в конфиг)
  const toggleTheme = () => {
    if (currentTheme.value === 'light') {
      currentTheme.value = 'dark';
    } else if (currentTheme.value === 'dark') {
      currentTheme.value = 'custom';
    } else {
      currentTheme.value = 'light';
    }
    const payload = {
      ...customTheme.value,
      active_theme: currentTheme.value
    };
    customTheme.value.active_theme = currentTheme.value;
    if (savedCustomTheme.value) {
      savedCustomTheme.value.active_theme = currentTheme.value;
    }
    axios.post('/api/theme', payload).catch(() => {});
  };

  // Следим за изменением темы и применяем соответствующий класс
  watch([currentTheme, customTheme], () => {
    localStorage.setItem('app-theme', currentTheme.value);
    document.documentElement.className = `theme-${currentTheme.value}`;
    applyTheme();
  }, { deep: true, immediate: true });

  // Инициализация при создании стора
  fetchCustomTheme();

  return {
    currentTheme,
    customTheme,
    savedCustomTheme,
    isThemeModalOpen,
    bgTimestamp, // Экспортируем кэш-брейкер
    toggleTheme,
    fetchCustomTheme,
    saveCustomTheme,
    uploadBackgroundFile,
    deleteBackgroundFile,
    previewTheme,
    revertPreview,
    hexToRgbString,
    rgbStringToHex
  };
});