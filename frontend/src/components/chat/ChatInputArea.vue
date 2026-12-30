<!-- live-context-ai-chat/frontend/src/components/chat/ChatInputArea.vue -->
<template>
  <div class="flex flex-col gap-3 p-4 bg-crust/50 border-t border-borderLine/30 backdrop-blur-md">
    
    <!-- Индикатор перетаскивания файлов (Drag overlay) -->
    <div 
      v-if="isDragging" 
      class="absolute inset-0 z-50 bg-accent/10 border-2 border-dashed border-accent flex items-center justify-center backdrop-blur-sm transition-all pointer-events-none"
    >
      <div class="bg-crust p-4 rounded-xl shadow-2xl border border-accent/50 flex flex-center gap-3 animate-bounce">
        <Upload class="text-accent" />
        <span class="font-bold text-accent">{{ localeStore.t('chat.dragOverlay') }}</span>
      </div>
    </div>

    <!-- Область превью загруженных файлов и изображений -->
    <div v-if="pendingImages.length > 0 || pendingFiles.length > 0" class="flex flex-wrap gap-2 pb-2">
      <!-- Изображения -->
      <div
        v-for="(imgUrl, index) in pendingImages"
        :key="'img-'+index"
        class="relative group w-20 h-20 rounded-lg overflow-hidden border border-borderLine bg-mantle shadow-sm"
      >
        <img :src="imgUrl" class="w-full h-full object-cover" />
        <button
          @click="removeImage(index)"
          class="absolute top-1 right-1 bg-crust/80 text-text p-0.5 rounded-full opacity-0 group-hover:opacity-100 transition-opacity hover:bg-accent"
        >
          <X class="w-3 h-3" />
        </button>
      </div>

      <!-- Файлы (Код/Текст) -->
      <div
        v-for="(fileUrl, index) in pendingFiles"
        :key="'file-'+index"
        class="relative group flex items-center gap-2 px-3 py-2 bg-accent/5 border border-accent/20 rounded-xl max-w-[200px]"
      >
        <FileCode class="w-4 h-4 text-accent" />
        <span class="text-[10px] font-mono truncate text-text/80 flex-1">
          {{ fileUrl.split('_').slice(2).join('_') }}
        </span>
        <button
          @click="removeFile(index)"
          class="text-subtext/40 hover:text-red-400 transition-colors"
        >
          <X class="w-3.5 h-3.5" />
        </button>
      </div>
      
      <!-- Лоадер загрузки новых файлов -->
      <div v-if="isUploading" class="w-20 h-20 rounded-lg border border-dashed border-borderLine flex items-center justify-center animate-pulse bg-mantle/50">
        <Loader2 class="w-5 h-5 text-subtext animate-spin" />
      </div>
    </div>

    <!-- Основная зона ввода -->
    <div 
      class="relative flex items-end gap-2 bg-surface/30 border border-borderLine/50 rounded-2xl p-2 focus-within:border-accent/50 focus-within:ring-1 focus-within:ring-accent/20 transition-all shadow-inner"
      v-on="dragEvents"
    >
      <!-- Кнопка прикрепления файлов -->
      <label 
        class="flex-shrink-0 p-2 cursor-pointer text-subtext hover:text-accent transition-colors rounded-xl hover:bg-accent/5"
        :title="localeStore.currentLang === 'ru' ? 'Прикрепить изображения или код' : 'Attach images or code'"
      >
        <input
          type="file"
          class="hidden"
          multiple
          @change="handleFileSelect"
        />
        <Paperclip class="w-5 h-5" />
      </label>

      <!-- Текстовое поле -->
      <textarea
        ref="inputRef"
        v-model="text"
        rows="1"
        :placeholder="localeStore.t('chat.placeholder')"
        class="w-full bg-transparent border-none focus:ring-0 text-sm text-text placeholder:text-subtext/40 resize-none py-2 px-2 max-h-60 overflow-y-auto custom-scrollbar"
        @keydown.enter.exact.prevent="handleSubmit"
      ></textarea>

      <!-- Кнопка отправки / Остановки -->
      <button
        v-if="!chatStore.isStreaming"
        @click="handleSubmit"
        :disabled="!canSend"
        class="flex-shrink-0 p-2.5 rounded-xl transition-all"
        :class="canSend ? 'bg-accent text-crust hover:scale-105 active:scale-95 shadow-lg shadow-accent/20' : 'bg-surface text-subtext/30 cursor-not-allowed'"
      >
        <SendHorizonal class="w-5 h-5" />
      </button>

      <button
        v-else
        @click="handleStop"
        class="flex-shrink-0 p-2.5 bg-white text-crust rounded-xl hover:bg-accent hover:text-crust transition-all animate-pulse"
        :title="localeStore.t('chat.stopGen')"
      >
        <Square class="w-5 h-5 fill-current" />
      </button>
    </div>

    <!-- Индикатор токенов -->
    <div v-if="workspaceStore.currentWorkspace" class="flex items-center justify-between px-1">
      <TokenEstimator
        :workspace="workspaceStore.currentWorkspace"
        :current-input="text"
      />
    </div>

    <!-- Уведомление о хранении скриншотов на диске -->
    <!-- Уведомление о хранении скриншотов на диске (показывается только при наличии картинок) -->
    <p
      v-if="pendingImages.length > 0"
      class="text-[9px] text-subtext/40 px-1 leading-snug mt-1 animate-in fade-in duration-200"
    >
      <template v-if="localeStore.currentLang === 'ru'">
        * Загруженные скриншоты не удаляются автоматически из файловой системы при удалении в чате или рабочего пространства и хранятся локально на сервере в папке
        <code class="text-[8px] bg-transparent p-0 text-accent/60 font-mono">backend/data/temp_paste</code>. При необходимости вы можете очистить их вручную.
      </template>
      <template v-else>
        * Uploaded screenshots are not automatically deleted from the filesystem when removed from chat or workspace, and are stored locally on the server in the
        <code class="text-[8px] bg-transparent p-0 text-accent/60 font-mono">backend/data/temp_paste</code> folder. You can clean them up manually if needed.
      </template>
    </p>
  </div>
</template>

<script setup>
import { ref, computed, watch, nextTick, onUnmounted } from 'vue';
import { Paperclip, SendHorizonal, X, Loader2, Upload, Square, FileCode } from 'lucide-vue-next';
import { useWorkspaceStore } from '@/stores/workspaceStore.js';
import { useChatStore } from '@/stores/chatStore.js';
import { useLocaleStore } from '@/stores/localeStore.js';
import { useDragDrop } from '@/composables/useDragDrop.js';
import { useClipboard } from '@/composables/useClipboard.js';
import { uploadImages } from '@/api/files.js';
import TokenEstimator from '@/components/chat/TokenEstimator.vue';

const workspaceStore = useWorkspaceStore();
const chatStore = useChatStore();
const localeStore = useLocaleStore();

const text = ref('');
const inputRef = ref(null);
const pendingImages = ref([]);
const pendingFiles = ref([]);
const isUploading = ref(false);
let debounceTimer = null;

/**
 * Логика точного подсчета токенов через бэкенд
 */
const triggerTokenCount = () => {
  if (debounceTimer) clearTimeout(debounceTimer);
  debounceTimer = setTimeout(() => {
    // Считаем общий вес картинок и файлов
    workspaceStore.updateTokenCount(text.value, [...pendingImages.value, ...pendingFiles.value]);
  }, 400);
};

const canSend = computed(() => (text.value.trim().length > 0 || pendingImages.value.length > 0 || pendingFiles.value.length > 0) && !isUploading.value);

// --- Логика файлов ---

const onFilesReady = async (files) => {
  if (!workspaceStore.currentWorkspaceId) return;

  isUploading.value = true;
  try {
    const paths = await uploadImages(workspaceStore.currentWorkspaceId, files);
    paths.forEach(p => {
      // Бэкенд помечает картинки префиксом img_
      if (p.includes('/img_')) pendingImages.value.push(p);
      else pendingFiles.value.push(p);
    });
    triggerTokenCount();
  } catch (e) {
    console.error('Ошибка загрузки:', e);
  } finally {
    isUploading.value = false;
  }
};

const handleFileSelect = (e) => {
  const files = Array.from(e.target.files);
  if (files.length > 0) onFilesReady(files);
  e.target.value = '';
};

const removeImage = (index) => {
  pendingImages.value.splice(index, 1);
  triggerTokenCount();
};

const removeFile = (index) => {
  pendingFiles.value.splice(index, 1);
  triggerTokenCount();
};

// Использование composables
const { isDragging, dragEvents } = useDragDrop(onFilesReady);
useClipboard(onFilesReady, inputRef);

// --- Логика ввода ---

const adjustHeight = () => {
  const el = inputRef.value;
  if (!el) return;
  el.style.height = 'auto';
  el.style.height = el.scrollHeight + 'px';
};

// Следим за текстом: меняем высоту и считаем токены
watch(text, () => {
  adjustHeight();
  triggerTokenCount();
});

const handleSubmit = async () => {
  if (!canSend.value) return;

  const currentText = text.value;
  const currentImages = [...pendingImages.value];
  const currentFiles = [...pendingFiles.value];
  const wsId = workspaceStore.currentWorkspaceId;

  // 1. Очищаем форму
  text.value = '';
  pendingImages.value = [];
  pendingFiles.value = [];

  // 2. СБРОС ВЫСОТЫ
  await nextTick();
  adjustHeight();

  // 3. Отправляем сообщение в чат
  await chatStore.sendMessage(wsId, currentText, currentImages, currentFiles);

  // После того как сообщение ушло в историю,
  // просим бэкенд обновить "базовый" вес контекста воркспейса
  workspaceStore.updateTokenCount('', []);
};
const handleStop = () => {
  chatStore.stopGeneration(workspaceStore.currentWorkspaceId); // Корректно завершаем соединение на бэкенде
};

// При смене воркспейса: фокус + первичный обсчет веса (файлы + история)
watch(() => workspaceStore.currentWorkspaceId, (newId) => {
  if (newId) {
    workspaceStore.updateTokenCount('', []);
    nextTick(() => inputRef.value?.focus());
  }
}, { immediate: true });

onUnmounted(() => {
  if (debounceTimer) clearTimeout(debounceTimer);
});
</script>