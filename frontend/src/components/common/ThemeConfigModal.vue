<!-- frontend/src/components/common/ThemeConfigModal.vue -->
<template>
  <transition name="fade">
    <div
      v-if="themeStore.isThemeModalOpen"
      class="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-crust/80 backdrop-blur-sm"
      @click.self="close"
    >
      <div class="bg-mantle w-full max-w-lg rounded-2xl border border-borderLine shadow-2xl p-5 flex flex-col gap-4 animate-in fade-in zoom-in-95 duration-150">

        <!-- Шапка -->
        <div class="flex items-center justify-between border-b border-borderLine/30 pb-3">
          <div class="flex items-center gap-2">
            <Palette class="w-5 h-5 text-accent" />
            <h3 class="text-sm font-bold uppercase tracking-wider text-text">{{ localeStore.t('theme.title') }}</h3>
          </div>
          <button @click="close" class="text-subtext hover:text-accent transition-colors">
            <X class="w-4 h-4" />
          </button>
        </div>

        <!-- Содержимое настроек -->
        <div class="flex flex-col gap-4 max-h-[60vh] overflow-y-auto pr-1 custom-scrollbar">

          <!-- Настройка цветовой схемы Markdown -->
          <div class="p-3 bg-crust/50 rounded-xl border border-borderLine/20 flex flex-col gap-1.5">
            <div class="flex items-center justify-between">
              <label class="text-xs font-semibold text-text">{{ localeStore.t('theme.scheme') }}</label>
              <div class="flex items-center gap-1 bg-surface rounded-lg p-0.5 border border-borderLine/30">
                <button
                  @click="setScheme('light')"
                  class="px-2.5 py-1 text-[10px] font-bold rounded-md transition-all uppercase"
                  :class="localTheme.color_scheme === 'light' ? 'bg-white text-black shadow-sm' : 'text-subtext'"
                >
                  Light
                </button>
                <button
                  @click="setScheme('dark')"
                  class="px-2.5 py-1 text-[10px] font-bold rounded-md transition-all uppercase"
                  :class="localTheme.color_scheme === 'dark' ? 'bg-base text-text shadow-sm' : 'text-subtext'"
                >
                  Dark
                </button>
              </div>
            </div>
            <p class="text-[10px] text-subtext/60 leading-tight">
              {{ localeStore.t('theme.schemeHelp') }}
            </p>
          </div>

          <!-- Фоновое изображение -->
          <div class="p-3 bg-crust/50 rounded-xl border border-borderLine/20 flex flex-col gap-3">
            <div class="flex items-center justify-between">
              <label class="text-xs font-semibold text-text">{{ localeStore.t('theme.bgTitle') }}</label>
              <ImageIcon class="w-4 h-4 text-accent/60" />
            </div>

            <div class="flex items-center gap-3">
              <div v-if="localTheme.background_image" class="relative w-16 h-16 rounded-lg overflow-hidden border border-borderLine bg-crust shadow-inner flex-shrink-0">
                <!-- Обходим кэш миниатюры через ?t= -->
                <img :src="`${localTheme.background_image}?t=${themeStore.bgTimestamp}`" class="w-full h-full object-cover" />
              </div>
              <div v-else class="w-16 h-16 rounded-lg border border-dashed border-borderLine flex items-center justify-center text-[10px] text-subtext/30 flex-shrink-0">
                {{ localeStore.t('theme.noBg') }}
              </div>

              <div class="flex-1 flex gap-2">
                <label v-if="!localTheme.background_image" class="flex-1 py-1.5 px-3 bg-accent text-crust font-bold text-center text-xs rounded-lg cursor-pointer hover:scale-[1.02] active:scale-95 transition-all">
                  {{ localeStore.t('theme.uploadBg') }}
                  <input type="file" class="hidden" accept="image/*" @change="handleBgUpload" />
                </label>
                <button v-else @click="handleBgDelete" class="flex-1 py-1.5 px-3 bg-red-500/10 text-red-400 font-bold text-xs rounded-lg hover:bg-red-500/20 transition-all">
                  {{ localeStore.t('theme.deleteBg') }}
                </button>
              </div>
            </div>
          </div>

          <!-- Слайдеры стеклянного дизайна (Glassmorphism) и маски контраста -->
          <div v-if="localTheme.background_image" class="p-3 bg-crust/50 rounded-xl border border-borderLine/20 flex flex-col gap-4 animate-in fade-in duration-200">
            <!-- Непрозрачность подложки сайдбаров -->
            <div class="flex flex-col gap-1.5">
              <div class="flex justify-between items-center px-1">
                <label class="text-[11px] text-subtext/60 font-semibold">{{ localeStore.t('theme.opacity') }}</label>
                <span class="text-[10px] font-mono text-accent bg-accent/10 px-2 py-0.5 rounded">
                  {{ Math.round((localTheme.sidebar_opacity !== undefined ? localTheme.sidebar_opacity : 1.0) * 100) }}%
                </span>
              </div>
              <input
                type="range"
                min="0"
                max="100"
                step="5"
                :value="Math.round((localTheme.sidebar_opacity !== undefined ? localTheme.sidebar_opacity : 1.0) * 100)"
                @input="e => localTheme.sidebar_opacity = parseFloat(e.target.value) / 100"
                class="w-full h-1.5 bg-crust rounded-lg appearance-none cursor-pointer accent-accent"
              />
            </div>

            <!-- Размытие сайдбаров (Blur) -->
            <div class="flex flex-col gap-1.5">
              <div class="flex justify-between items-center px-1">
                <label class="text-[11px] text-subtext/60 font-semibold">{{ localeStore.t('theme.blur') }}</label>
                <span class="text-[10px] font-mono text-accent bg-accent/10 px-2 py-0.5 rounded">
                  {{ localTheme.sidebar_blur || 0 }} px
                </span>
              </div>
              <input
                type="range"
                min="0"
                max="20"
                step="1"
                v-model.number="localTheme.sidebar_blur"
                class="w-full h-1.5 bg-crust rounded-lg appearance-none cursor-pointer accent-accent"
              />
            </div>

            <!-- Контрастность наложения -->
            <div class="flex flex-col gap-1.5">
              <div class="flex justify-between items-center px-1">
                <label class="text-[11px] text-subtext/60 font-semibold">{{ localeStore.t('theme.contrast') }}</label>
                <span class="text-[10px] font-mono text-accent bg-accent/10 px-2 py-0.5 rounded">
                  {{ localTheme.bg_contrast || 0 }}%
                </span>
              </div>
              <input
                type="range"
                min="0"
                max="100"
                step="5"
                v-model.number="localTheme.bg_contrast"
                class="w-full h-1.5 bg-crust rounded-lg appearance-none cursor-pointer accent-accent"
              />
              <p class="text-[9px] text-subtext/30 px-1 italic">
                {{ localeStore.t('theme.contrastHelp') }}
              </p>
            </div>
          </div>

          <!-- Подложки ленты чата и сообщений (доступны всегда) -->
          <div class="p-3 bg-crust/50 rounded-xl border border-borderLine/20 flex flex-col gap-4 animate-in fade-in duration-200">
            <!-- Подложка ленты чата -->
            <div class="flex flex-col gap-2">
              <label class="flex items-center justify-between cursor-pointer select-none px-1">
                <span class="text-[11px] text-subtext/60 font-semibold">{{ localeStore.t('theme.chatBg') }}</span>
                <input
                  type="checkbox"
                  v-model="localTheme.chat_bg_enabled"
                  class="w-3.5 h-3.5 rounded border-borderLine text-accent focus:ring-accent accent-accent cursor-pointer"
                />
              </label>

              <div v-if="localTheme.chat_bg_enabled" class="flex flex-col gap-1.5 pl-1 animate-in fade-in duration-150">
                <div class="flex justify-between items-center">
                  <span class="text-[10px] text-subtext/50">{{ localeStore.t('theme.chatBgOpacity') }}</span>
                  <span class="text-[10px] font-mono text-accent bg-accent/10 px-1.5 py-0.5 rounded">
                    {{ Math.round((localTheme.chat_bg_opacity !== undefined ? localTheme.chat_bg_opacity : 0.5) * 100) }}%
                  </span>
                </div>
                <input
                  type="range"
                  min="0"
                  max="100"
                  step="5"
                  :value="Math.round((localTheme.chat_bg_opacity !== undefined ? localTheme.chat_bg_opacity : 0.5) * 100)"
                  @input="e => localTheme.chat_bg_opacity = parseFloat(e.target.value) / 100"
                  class="w-full h-1 bg-crust rounded-lg appearance-none cursor-pointer accent-accent"
                />
              </div>
            </div>

            <!-- Подложка сообщений -->
            <div class="flex flex-col gap-2 border-t border-borderLine/10 pt-3">
              <label class="flex items-center justify-between cursor-pointer select-none px-1">
                <span class="text-[11px] text-subtext/60 font-semibold">{{ localeStore.t('theme.messageBg') }}</span>
                <input
                  type="checkbox"
                  v-model="localTheme.message_bg_enabled"
                  class="w-3.5 h-3.5 rounded border-borderLine text-accent focus:ring-accent accent-accent cursor-pointer"
                />
              </label>

              <div v-if="localTheme.message_bg_enabled" class="flex flex-col gap-1.5 pl-1 animate-in fade-in duration-150">
                <div class="flex justify-between items-center">
                  <span class="text-[10px] text-subtext/50">{{ localeStore.t('theme.messageBgOpacity') }}</span>
                  <span class="text-[10px] font-mono text-accent bg-accent/10 px-1.5 py-0.5 rounded">
                    {{ Math.round((localTheme.message_bg_opacity !== undefined ? localTheme.message_bg_opacity : 0.5) * 100) }}%
                  </span>
                </div>
                <input
                  type="range"
                  min="0"
                  max="100"
                  step="5"
                  :value="Math.round((localTheme.message_bg_opacity !== undefined ? localTheme.message_bg_opacity : 0.5) * 100)"
                  @input="e => localTheme.message_bg_opacity = parseFloat(e.target.value) / 100"
                  class="w-full h-1 bg-crust rounded-lg appearance-none cursor-pointer accent-accent"
                />
              </div>
            </div>
          </div>

          <!-- Сетка элементов палитры -->
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3.5">
            <div
              v-for="colorField in colorFields"
              :key="colorField.key"
              class="flex items-center justify-between p-2.5 bg-crust/30 rounded-xl border border-borderLine/20 gap-3"
            >
              <div class="flex flex-col min-w-0">
                <span class="text-xs font-semibold text-text truncate">{{ localeStore.t('theme.colors.' + colorField.key) }}</span>
                <span class="text-[9px] font-mono text-subtext/50 truncate">--color-{{ colorField.key }}</span>
              </div>
              <div class="flex items-center gap-2 flex-shrink-0">
                <span class="text-[10px] font-mono text-subtext/70 bg-surface/50 px-1.5 py-0.5 rounded">
                  {{ localTheme.colors[colorField.key] }}
                </span>
                <input
                  type="color"
                  :value="themeStore.rgbStringToHex(localTheme.colors[colorField.key])"
                  @input="e => updateColor(colorField.key, e.target.value)"
                  class="w-7 h-7 rounded-lg border border-borderLine/50 cursor-pointer overflow-hidden p-0 bg-transparent flex-shrink-0"
                />
              </div>
            </div>
          </div>
        </div>

        <!-- Подвал / Действия -->
        <div class="flex items-center justify-between border-t border-borderLine/30 pt-3 mt-1">
          <button
            @click="handlePreview"
            class="px-4 py-2 text-xs font-semibold text-accent hover:bg-accent/10 border border-accent/20 rounded-lg transition-all active:scale-95"
          >
            {{ localeStore.t('theme.preview') }}
          </button>

          <div class="flex gap-2">
            <button
              @click="handleReset"
              class="px-4 py-2 text-xs font-semibold text-subtext hover:bg-surface rounded-lg border border-borderLine/40 transition-colors"
            >
              {{ localeStore.t('theme.reset') }}
            </button>
            <button
              @click="handleSave"
              class="px-5 py-2 text-xs font-bold bg-accent text-crust rounded-lg hover:scale-[1.02] active:scale-95 transition-all shadow-lg shadow-accent/20"
            >
              {{ localeStore.t('theme.save') }}
            </button>
          </div>
        </div>
      </div>
    </div>
  </transition>
</template>

<script setup>
import { ref, watch } from 'vue';
import { Palette, X, Image as ImageIcon } from 'lucide-vue-next';
import { useThemeStore } from '@/stores/themeStore.js';
import { useLocaleStore } from '@/stores/localeStore.js';

const themeStore = useThemeStore();
const localeStore = useLocaleStore();

// Локальный черновик настроек темы
const localTheme = ref({
  active_theme: 'light',
  color_scheme: 'dark',
  colors: {},
  background_image: '',
  sidebar_opacity: 1.0,
  sidebar_blur: 0,
  bg_contrast: 0,
  chat_bg_enabled: false,
  chat_bg_opacity: 0.5,
  message_bg_enabled: false,
  message_bg_opacity: 0.5
});

const handleBgUpload = async (e) => {
  const files = e.target.files;
  if (!files || files.length === 0) return;

  try {
    // Передаем первый выбранный файл (files[0]) на бэкенд
    await themeStore.uploadBackgroundFile(files[0]);
    // Привязываем новый фон к локальной переменной
    localTheme.value.background_image = themeStore.customTheme.background_image;
    // Делаем автопревью
    handlePreview();
  } catch (err) {
    console.error(err);
  } finally {
    e.target.value = '';
  }
};

const handleBgDelete = async () => {
  await themeStore.deleteBackgroundFile();
  localTheme.value.background_image = '';
  localTheme.value.bg_contrast = 0;
  localTheme.value.sidebar_blur = 0;
  localTheme.value.sidebar_opacity = 1.0;
  handlePreview();
};

const setScheme = (scheme) => {
  localTheme.value.color_scheme = scheme;
};

// Названия и описание параметров
const colorFields = [
  { key: 'base', label: 'Основной фон' },
  { key: 'mantle', label: 'Второстепенный фон' },
  { key: 'crust', label: 'Панели и заголовки' },
  { key: 'text', label: 'Основной текст' },
  { key: 'subtext', label: 'Второстепенный текст' },
  { key: 'accent', label: 'Цвет акцента' },
  { key: 'surface', label: 'Элементы интерфейса' },
  { key: 'border', label: 'Цвет рамок и линий' },
  { key: 'code-bg', label: 'Фон блоков кода' }
];

// Синхронизация при открытии окна
watch(() => themeStore.isThemeModalOpen, (isOpen) => {
  if (isOpen) {
    localTheme.value = JSON.parse(JSON.stringify(themeStore.customTheme));
  }
});

// Обновление локального цвета при изменении палитры
const updateColor = (key, hexValue) => {
  localTheme.value.colors[key] = themeStore.hexToRgbString(hexValue);
};

// Предпросмотр
const handlePreview = () => {
  themeStore.previewTheme(localTheme.value);
};

// Сохранить настройки (и применить кастомную тему)
const handleSave = async () => {
  themeStore.currentTheme = 'custom';
  localTheme.value.active_theme = 'custom';
  await themeStore.saveCustomTheme(localTheme.value);
  close();
};

// Сброс к последней сохраненной теме на бэкенде
const handleReset = () => {
  themeStore.revertPreview();
  localTheme.value = JSON.parse(JSON.stringify(themeStore.customTheme));
};

// Закрыть без отката предпросмотра
const close = () => {
  themeStore.isThemeModalOpen = false;
};
</script>

<style scoped>
.fade-enter-active, .fade-leave-active {
  transition: opacity 0.15s ease;
}
.fade-enter-from, .fade-leave-to {
  opacity: 0;
}

input[type="color"]::-webkit-color-swatch-wrapper {
  padding: 0;
}
input[type="color"]::-webkit-color-swatch {
  border: none;
  border-radius: 6px;
}

.custom-scrollbar::-webkit-scrollbar {
  width: 4px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: #45475a;
  border-radius: 10px;
}
</style>