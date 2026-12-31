<template>
  <div
    class="group relative flex flex-col p-2 mb-3 rounded-xl transition-all duration-150"
    :class="[
      'bg-transparent hover:bg-mantle/25',
      message.is_important ? 'bg-accent/5 ring-1 ring-accent/20' : '',
      themeStore.currentTheme === 'custom' && themeStore.customTheme.message_bg_enabled ? 'theme-custom-message-bg' : ''
    ]"
  >
    <!-- Верхняя техническая плашка -->
    <div class="flex items-center justify-between mb-1.5 px-1">
      <div class="flex items-center gap-2">
        <span
          class="text-xs font-semibold px-2.5 py-0.5 rounded-full"
          :class="isUser ? 'bg-surface text-text/80' : 'bg-accent/10 text-accent'"
        >
          {{ isUser ? localeStore.t('chat.user') : localeStore.t('chat.ai') }}
        </span>

        <span
          v-if="message.is_important"
          class="flex items-center gap-1 text-[11px] font-medium text-accent px-2 py-0.5 bg-accent/10 rounded"
        >
          <Pin class="w-3 h-3 fill-current" />
          {{ localeStore.t('chat.pinned') }}
        </span>
      </div>

      <span class="text-[10px] font-mono text-subtext/50">#{{ message.id }}</span>
    </div>

    <!-- Свернутый по умолчанию блок размышлений модели (<think>...</think> / ...</think>) -->
    <div
      v-if="!isEditing && !isUser && (thinkingText || isThinkingInProgress)"
      class="my-1.5 mx-1 rounded-xl border border-borderLine/35 bg-crust/45 overflow-hidden"
    >
      <button
        type="button"
        @click="isThinkingExpanded = !isThinkingExpanded"
        class="w-full px-3 py-1.5 flex items-center justify-between gap-2 text-[11px] font-semibold text-subtext/80 hover:text-text hover:bg-surface/35 transition-colors select-none"
      >
        <div class="flex items-center gap-1.5">
          <ChevronRight
            class="w-3.5 h-3.5 transition-transform duration-150"
            :class="{ 'rotate-90 text-accent': isThinkingExpanded }"
          />
          <span :class="{ 'animate-pulse text-accent': isThinkingInProgress }">
            {{ isThinkingInProgress ? localeStore.t('chat.thinkingInProgress') : localeStore.t('chat.thinkingTitle') }}
          </span>
        </div>
        <span class="text-[9px] font-mono text-subtext/40">
          {{ thinkingText.length }}
        </span>
      </button>

      <div
        v-show="isThinkingExpanded"
        class="px-3.5 py-2.5 border-t border-borderLine/20 text-xs text-subtext/80 whitespace-pre-wrap leading-relaxed font-sans max-h-80 overflow-y-auto custom-scrollbar"
      >{{ thinkingText }}</div>
    </div>

    <!-- Текстовое содержимое -->
    <div
      v-if="!isEditing && renderedContent"
      class="markdown-body text-sm text-text leading-relaxed break-words my-1 px-1"
      v-html="renderedContent"
      @click="handleMessageClick"
    ></div>

    <!-- Анимация активной генерации под текстом ответа модели (когда модель уже начала выдавать токены) -->
    <div
      v-if="isStreaming && !isEditing && message.content"
      class="mt-1.5 px-2.5 py-1 rounded-lg bg-accent/5 border border-accent/20 text-[11px] text-accent flex items-center gap-2 w-fit select-none"
    >
      <span class="flex gap-1">
        <span class="w-1.5 h-1.5 rounded-full bg-accent animate-bounce [animation-delay:-0.3s]"></span>
        <span class="w-1.5 h-1.5 rounded-full bg-accent animate-bounce [animation-delay:-0.15s]"></span>
        <span class="w-1.5 h-1.5 rounded-full bg-accent animate-bounce"></span>
      </span>
      <span class="font-medium">{{ localeStore.t('chat.streamingActive') }}</span>
    </div>

    <!-- Режим редактирования -->
    <div v-if="isEditing" class="flex flex-col gap-2 w-full animate-in fade-in duration-100 px-1">
      <textarea
        ref="editTextareaRef"
        v-model="editContent"
        rows="8"
        class="w-full bg-crust border border-borderLine/50 rounded-lg px-3 py-2 text-sm text-text font-sans focus:border-accent/50 focus:ring-1 focus:ring-accent/20 outline-none resize-y custom-scrollbar"
      ></textarea>

      <div class="flex gap-2 self-end">
        <button
          @click="cancelEdit"
          class="px-3 py-1.5 text-xs font-semibold text-subtext hover:bg-surface rounded-md border border-borderLine/40 transition-colors"
        >
          {{ localeStore.t('chat.cancel') }}
        </button>

        <button
          @click="saveEdit"
          :disabled="!editContent.trim()"
          class="px-3 py-1.5 text-xs font-bold bg-accent text-crust rounded-md hover:scale-[1.02] active:scale-95 transition-all shadow-sm disabled:opacity-30"
        >
          {{ localeStore.t('chat.save') }}
        </button>
      </div>
    </div>

    <!-- Компактная строка-сводка исполненных FS-действий под ответом модели -->
    <div
      v-if="fsSummaryLine"
      class="mt-1.5 px-2.5 py-1 rounded-md text-[11px] font-mono border flex items-center gap-1.5 w-fit max-w-full"
      :class="fsSummaryHasErrors
        ? 'bg-amber-500/10 text-amber-600 dark:text-amber-400 border-amber-500/25'
        : 'bg-accent/5 text-subtext border-borderLine/30'"
      :title="fsSummaryTooltip"
    >
      <span class="text-accent font-bold flex-shrink-0">⚙</span>
      <span class="truncate">{{ fsSummaryLine }}</span>
    </div>

    <!-- Блок прикрепленных текстовых файлов -->
    <div v-if="message.files && message.files.length > 0" class="flex flex-wrap gap-2 mt-2.5 px-1">
      <div
        v-for="(fileUrl, index) in message.files"
        :key="'msg-file-' + index"
        class="flex items-center gap-2 px-3 py-1.5 bg-surface border border-borderLine/50 rounded-lg text-xs text-subtext/80 shadow-sm"
      >
        <FileCode class="w-3.5 h-3.5 text-accent" />
        <span class="font-mono truncate max-w-[160px]" :title="fileUrl">
          {{ fileUrl.split('_').slice(2).join('_') }}
        </span>
      </div>
    </div>

    <!-- Блок прикрепленных картинок -->
    <div v-if="message.images && message.images.length > 0" class="flex flex-wrap gap-2 mt-2.5 px-1">
      <div
        v-for="(imgUrl, index) in message.images"
        :key="index"
        class="relative rounded-lg overflow-hidden border border-borderLine bg-crust max-w-[200px] aspect-video"
      >
        <img
          :src="imgUrl"
          alt="Вложение"
          class="object-cover w-full h-full cursor-pointer hover:scale-105 transition-transform duration-200"
          @click="activeModalImage = imgUrl"
        />
      </div>
    </div>

    <!-- Нижняя панель действий под сообщением (скрывается во время активного стриминга этого сообщения) -->
    <div v-if="!isEditing && !isStreaming" class="relative flex items-center justify-between mt-2 pt-1 px-1">
      <div class="flex items-center gap-1">
        <!-- Троеточие (всегда доступно, как в Google AI Studio) -->
        <div class="relative message-more-menu">
          <button
            @click.stop="toggleMenu"
            class="p-1.5 rounded-lg text-subtext/60 hover:text-text hover:bg-surface/60 transition-colors"
            :title="localeStore.t('chat.moreActions')"
          >
            <MoreHorizontal class="w-4 h-4" />
          </button>

          <!-- Выпадающее меню -->
          <div
            v-if="showMoreMenu"
            class="absolute left-0 bottom-full mb-1.5 w-52 bg-mantle border border-borderLine/60 rounded-xl shadow-2xl py-1.5 z-30 animate-in fade-in duration-100"
          >
            <button
              @click="copyAsText"
              class="w-full text-left px-3 py-1.5 text-xs text-text hover:bg-surface/60 flex items-center gap-2 transition-colors"
            >
              <FileText class="w-3.5 h-3.5 text-accent" />
              <span>{{ localeStore.t('chat.copyAsText') }}</span>
            </button>

            <button
              @click="copyAsMarkdown"
              class="w-full text-left px-3 py-1.5 text-xs text-text hover:bg-surface/60 flex items-center gap-2 transition-colors"
            >
              <Copy class="w-3.5 h-3.5 text-accent" />
              <span>{{ localeStore.t('chat.copyAsMarkdown') }}</span>
            </button>

            <button
              v-if="canRunFsManually"
              @click="runFsTagsManually"
              class="w-full text-left px-3 py-1.5 text-xs text-accent hover:bg-accent/10 flex items-center gap-2 transition-colors font-semibold"
            >
              <Play class="w-3.5 h-3.5 text-accent" />
              <span>{{ localeStore.t('chat.runFsTags') }}</span>
            </button>

            <div class="my-1 border-t border-borderLine/20"></div>

            <button
              @click="startEdit(); showMoreMenu = false"
              class="w-full text-left px-3 py-1.5 text-xs text-text hover:bg-surface/60 flex items-center gap-2 transition-colors"
            >
              <Pencil class="w-3.5 h-3.5 text-subtext" />
              <span>{{ localeStore.t('chat.edit') }}</span>
            </button>

            <button
              @click="$emit('toggle-pin', message); showMoreMenu = false"
              class="w-full text-left px-3 py-1.5 text-xs text-text hover:bg-surface/60 flex items-center gap-2 transition-colors"
            >
              <component :is="message.is_important ? PinOff : Pin" class="w-3.5 h-3.5 text-subtext" />
              <span>{{ message.is_important ? localeStore.t('chat.unpin') : localeStore.t('chat.pin') }}</span>
            </button>

            <button
              v-if="isLast"
              @click="$emit('regenerate'); showMoreMenu = false"
              class="w-full text-left px-3 py-1.5 text-xs text-text hover:bg-surface/60 flex items-center gap-2 transition-colors"
            >
              <RotateCcw class="w-3.5 h-3.5 text-subtext" />
              <span>{{ localeStore.t('chat.regenerate') }}</span>
            </button>

            <div class="my-1 border-t border-borderLine/20"></div>

            <button
              @click="$emit('delete', message.id); showMoreMenu = false"
              class="w-full text-left px-3 py-1.5 text-xs text-red-400 hover:bg-red-500/10 flex items-center gap-2 transition-colors"
            >
              <Trash2 class="w-3.5 h-3.5" />
              <span>{{ localeStore.t('chat.delete') }}</span>
            </button>
          </div>
        </div>

        <span
          v-if="copiedFeedback"
          class="text-[10px] font-semibold text-emerald-400 px-2 py-0.5 bg-emerald-500/10 rounded animate-in fade-in duration-150"
        >
          {{ copiedFeedback }}
        </span>
      </div>

      <!-- Быстрые иконки при наведении -->
      <div class="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity duration-150">
        <button
          v-if="isLast"
          @click="$emit('regenerate')"
          class="p-1.5 rounded-lg hover:bg-surface text-subtext hover:text-accent transition-colors"
          :title="localeStore.t('chat.regenerate')"
        >
          <RotateCcw class="w-3.5 h-3.5" />
        </button>

        <button
          @click="startEdit"
          class="p-1.5 rounded-lg hover:bg-surface text-subtext hover:text-text transition-colors"
          :title="localeStore.t('chat.edit')"
        >
          <Pencil class="w-3.5 h-3.5" />
        </button>

        <button
          @click="$emit('toggle-pin', message)"
          class="p-1.5 rounded-lg hover:bg-surface text-subtext hover:text-text transition-colors"
          :title="message.is_important ? localeStore.t('chat.unpin') : localeStore.t('chat.pin')"
        >
          <component
            :is="message.is_important ? PinOff : Pin"
            class="w-3.5 h-3.5"
            :class="{ 'text-accent': message.is_important }"
          />
        </button>

        <button
          @click="$emit('delete', message.id)"
          class="p-1.5 rounded-lg hover:bg-red-500/10 text-subtext hover:text-red-400 transition-colors"
          :title="localeStore.t('chat.delete')"
        >
          <Trash2 class="w-3.5 h-3.5" />
        </button>
      </div>
    </div>

    <!-- Полноэкранный просмотр картинок -->
    <div
      v-if="activeModalImage"
      class="fixed inset-0 bg-crust/90 z-[9999] flex items-center justify-center p-4 cursor-zoom-out"
      @click="activeModalImage = null"
    >
      <img
        :src="activeModalImage"
        alt="Полноэкранный просмотр"
        class="max-w-full max-h-full rounded-lg shadow-2xl object-contain"
      />
    </div>
  </div>
</template>

<script setup>
import { computed, nextTick, onMounted, onUnmounted, ref } from 'vue';
import {
  ChevronRight, Copy, FileCode, FileText, MoreHorizontal, Pencil, Pin, PinOff, Play, RotateCcw, Trash2
} from 'lucide-vue-next';
import {
  hasFsControlTags,
  parseThinkingContent,
  renderMarkdown,
  stripFsControlTags,
  stripMarkdownToText
} from '@/utils/markdown.js';
import { useThemeStore } from '@/stores/themeStore.js';
import { useLocaleStore } from '@/stores/localeStore.js';
import { useWorkspaceStore } from '@/stores/workspaceStore.js';

const themeStore = useThemeStore();
const localeStore = useLocaleStore();
const workspaceStore = useWorkspaceStore();

const props = defineProps({
  message: { type: Object, required: true },
  isLast: { type: Boolean, default: false },
  isStreaming: { type: Boolean, default: false }
});

const emit = defineEmits(['toggle-pin', 'delete', 'edit', 'regenerate', 'execute-fs']);

const activeModalImage = ref(null);
const isEditing = ref(false);
const editContent = ref('');
const editTextareaRef = ref(null);
const showMoreMenu = ref(false);
const copiedFeedback = ref('');
const isThinkingExpanded = ref(false);

const isUser = computed(() => props.message.role === 'user');
const autoInterpretFs = computed(() => workspaceStore.currentWorkspace?.auto_interpret_fs !== false);

// Отделяем блок размышлений (<think>...</think> или ...</think>) от основного ответа модели
const parsedMessage = computed(() => {
  const raw = props.message.content || '';
  if (isUser.value) {
    return { thinking: '', answer: raw, isThinkingInProgress: false };
  }
  return parseThinkingContent(raw);
});

const thinkingText = computed(() => parsedMessage.value.thinking);
const isThinkingInProgress = computed(() => parsedMessage.value.isThinkingInProgress);

// При включённой автоинтерпретации скрываем из чата только управляющие FS-теги в ответах модели.
// В JSON на диске всегда сохраняется оригинальный контент ответа.
const displayContent = computed(() => {
  const answer = parsedMessage.value.answer;
  if (!isUser.value && autoInterpretFs.value) {
    return stripFsControlTags(answer, { stripIncomplete: true });
  }
  return answer;
});

const renderedContent = computed(() => renderMarkdown(displayContent.value));

// Показывать кнопку «Выполнить FS теги» в меню троеточия, если автоинтерпретация выключена
const canRunFsManually = computed(() => {
  if (autoInterpretFs.value) return false;
  return !isUser.value || hasFsControlTags(props.message.content || '');
});

const fsSummaryTooltip = computed(() => {
  const evs = props.message.fs_events || [];
  return evs.map((ev) => `${ev.success ? '✓' : '✕'} ${ev.message}`).join('\n');
});

const fsSummaryHasErrors = computed(() => {
  const evs = props.message.fs_events || [];
  return evs.some((ev) => !ev.success);
});

const fsSummaryLine = computed(() => {
  const evs = props.message.fs_events || [];
  if (evs.length === 0) return '';

  let goalUpdated = false;
  let memAdded = 0;
  let memEdited = 0;
  let memDeleted = 0;
  let msgsDeleted = 0;
  let errors = 0;

  for (const ev of evs) {
    if (!ev.success) {
      errors += 1;
      continue;
    }
    if (ev.tag === 'fs_goal') goalUpdated = true;
    else if (ev.tag === 'fs_memory' && ev.action === 'add') memAdded += 1;
    else if (ev.tag === 'fs_memory' && ev.action === 'edit') memEdited += 1;
    else if (ev.tag === 'fs_memory' && ev.action === 'delete') memDeleted += 1;
    else if (ev.tag === 'fs_delete_message') msgsDeleted += 1;
  }

  const parts = [];
  if (goalUpdated) parts.push(localeStore.t('chat.fsSummaryGoalUpdated'));
  if (memAdded > 0) parts.push(`${localeStore.t('chat.fsSummaryMemAdded')}: ${memAdded}`);
  if (memEdited > 0) parts.push(`${localeStore.t('chat.fsSummaryMemEdited')}: ${memEdited}`);
  if (memDeleted > 0) parts.push(`${localeStore.t('chat.fsSummaryMemDeleted')}: ${memDeleted}`);
  if (msgsDeleted > 0) parts.push(`${localeStore.t('chat.fsSummaryMsgsDeleted')}: ${msgsDeleted}`);
  if (errors > 0) {
    if (parts.length === 0 && evs.length === 1) {
      parts.push(evs[0].message);
    } else {
      parts.push(`${localeStore.t('chat.fsSummaryErrors')}: ${errors}`);
    }
  }
  return parts.join(' • ');
});

const toggleMenu = () => {
  showMoreMenu.value = !showMoreMenu.value;
};

const closeMenus = (e) => {
  if (showMoreMenu.value && !e.target.closest('.message-more-menu')) {
    showMoreMenu.value = false;
  }
};

onMounted(() => window.addEventListener('click', closeMenus));
onUnmounted(() => window.removeEventListener('click', closeMenus));

const showCopied = (label) => {
  copiedFeedback.value = label;
  setTimeout(() => {
    copiedFeedback.value = '';
  }, 1800);
};

const copyAsText = async () => {
  showMoreMenu.value = false;
  const plain = stripMarkdownToText(displayContent.value || '');
  await navigator.clipboard.writeText(plain);
  showCopied(localeStore.t('chat.copied'));
};

const copyAsMarkdown = async () => {
  showMoreMenu.value = false;
  await navigator.clipboard.writeText(displayContent.value || '');
  showCopied(localeStore.t('chat.copied'));
};

const runFsTagsManually = () => {
  showMoreMenu.value = false;
  emit('execute-fs', props.message.id);
};

const startEdit = () => {
  editContent.value = props.message.content;
  isEditing.value = true;
  nextTick(() => editTextareaRef.value?.focus());
};

const cancelEdit = () => {
  isEditing.value = false;
  editContent.value = '';
};

const saveEdit = () => {
  const content = editContent.value.trim();
  if (content && content !== props.message.content) {
    emit('edit', props.message.id, content);
  }
  isEditing.value = false;
};

const handleMessageClick = (e) => {
  const copyBtn = e.target.closest('.copy-button');
  if (copyBtn) {
    const code = decodeURIComponent(copyBtn.dataset.code);
    navigator.clipboard.writeText(code).then(() => {
      const span = copyBtn.querySelector('span');
      const originalText = span.innerText;
      copyBtn.classList.add('copied');
      span.innerText = 'Copied!';
      setTimeout(() => {
        copyBtn.classList.remove('copied');
        span.innerText = originalText;
      }, 2000);
    });
  }
};
</script>

<style>
.markdown-body p {
  margin-bottom: 0.75rem;
}
.markdown-body p:last-child {
  margin-bottom: 0 !important;
}
.code-block-wrapper {
  background-color: rgb(var(--color-code-bg)) !important;
  border: 1px solid rgb(var(--color-border) / 0.8) !important;
  border-radius: 12px;
  margin: 1rem 0 !important;
  position: relative;
  display: block;
  overflow: hidden;
}
.markdown-body code {
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  font-size: 0.875em;
  background-color: rgb(var(--color-mantle));
  color: rgb(var(--color-accent));
  padding: 0.15rem 0.3rem;
  border-radius: 4px;
}
.markdown-body pre code {
  background-color: transparent;
  color: inherit;
  padding: 0;
}
.copy-button.copied {
  color: #1a7f37 !important;
  border-color: #1a7f37 !important;
}
.markdown-body ul, .markdown-body ol {
  margin-left: 1.5rem;
  margin-bottom: 0.75rem;
  list-style-type: disc;
}
.markdown-body ol { list-style-type: decimal; }
.markdown-body a { color: rgb(var(--color-accent)); text-decoration: underline; }
.markdown-body blockquote {
  border-left: 4px solid rgb(var(--color-accent));
  padding-left: 1rem;
  color: rgb(var(--color-subtext));
  font-style: italic;
  margin: 0.75rem 0;
}
</style>