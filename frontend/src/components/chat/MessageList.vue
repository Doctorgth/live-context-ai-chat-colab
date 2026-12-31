<template>
  <div
    ref="scrollContainer"
    class="flex-1 overflow-y-auto overscroll-contain px-4 py-6 custom-scrollbar scroll-smooth"
    @scroll="handleScroll"
  >
    <div v-if="chat_history.length === 0 && !chatStore.isLoadingHistory && !chatStore.isStreaming" class="flex-1 flex flex-col items-center justify-center p-6 text-center bg-base overflow-y-auto h-full">
      <div class="relative mb-6">
        <div class="absolute inset-0 bg-accent/20 blur-3xl rounded-full"></div>
        <div class="relative w-20 h-20 rounded-2xl bg-surface flex items-center justify-center border border-borderLine/50 shadow-2xl">
          <Layout class="w-10 h-10 text-accent" />
        </div>
      </div>

      <h2 class="text-xl font-black text-text mb-2 tracking-tight">{{ localeStore.t('chat.emptyTitle') }}</h2>
      <p class="text-subtext/60 max-w-md leading-relaxed text-xs">
        {{ localeStore.t('chat.emptySub') }}
      </p>

      <div class="mt-8 grid grid-cols-1 sm:grid-cols-3 gap-4 w-full max-w-xl">
        <div class="p-4 rounded-2xl bg-surface/20 border border-borderLine/20 flex flex-col items-center gap-2">
          <Brain class="w-5 h-5 text-accent/60" />
          <span class="text-[11px] font-bold uppercase text-subtext/40 tracking-wider">{{ localeStore.t('chat.emptyMemory') }}</span>
          <span class="text-xs text-subtext/80">{{ localeStore.t('chat.emptyMemorySub') }}</span>
        </div>
        <div class="p-4 rounded-2xl bg-surface/20 border border-borderLine/20 flex flex-col items-center gap-2">
          <Sparkles class="w-5 h-5 text-accent/60" />
          <span class="text-[11px] font-bold uppercase text-subtext/40 tracking-wider">{{ localeStore.t('chat.emptyOptimize') }}</span>
          <span class="text-xs text-subtext/80">{{ localeStore.t('chat.emptyOptimizeSub') }}</span>
        </div>
        <div class="p-4 rounded-2xl bg-surface/20 border border-borderLine/20 flex flex-col items-center gap-2">
          <Cloud class="w-5 h-5 text-accent/60" />
          <span class="text-[11px] font-bold uppercase text-subtext/40 tracking-wider">{{ localeStore.t('chat.emptyDrive') }}</span>
          <span class="text-xs text-subtext/80">{{ localeStore.t('chat.emptyDriveSub') }}</span>
        </div>
      </div>
    </div>

    <div
      v-else
      class="max-w-5xl mx-auto flex flex-col gap-4 transition-all duration-300"
      :class="[
        themeStore.currentTheme === 'custom' && themeStore.customTheme.chat_bg_enabled ? 'theme-custom-chat-timeline' : ''
      ]"
    >
      <div ref="topTrigger" class="h-10 w-full flex items-center justify-center">
        <Loader2 v-if="chatStore.isLoadingHistory" class="w-5 h-5 animate-spin text-accent/30" />
      </div>

      <MessageItem
        v-for="(msg, index) in chat_history"
        :key="msg.id"
        :id="'message-' + msg.id"
        :message="msg"
        :is-last="index === chat_history.length - 1"
        :is-streaming="chatStore.isStreaming && index === chat_history.length - 1 && msg.role === 'assistant'"
        @toggle-pin="handleTogglePin"
        @delete="handleDelete"
        @edit="handleEdit"
        @regenerate="handleRegenerate"
        @execute-fs="handleExecuteFs"
      />

      <LoaderIndicator v-if="showLoader" />
      <div ref="bottomAnchor" class="h-4 w-full"></div>
    </div>

    <transition name="fade">
      <button
        v-if="!isAtBottom && chat_history.length > 0"
        @click="scrollToBottom(true)"
        class="fixed bottom-32 right-12 p-3 rounded-full bg-accent text-crust shadow-2xl hover:scale-110 active:scale-95 transition-all z-40"
      >
        <ArrowDown class="w-5 h-5" />
      </button>
    </transition>
  </div>
</template>

<script setup>
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from 'vue';
import { ArrowDown, Brain, Cloud, Layout, Loader2, Sparkles } from 'lucide-vue-next';
import { useChatStore } from '@/stores/chatStore.js';
import { useWorkspaceStore } from '@/stores/workspaceStore.js';
import { useThemeStore } from '@/stores/themeStore.js';
import { useLocaleStore } from '@/stores/localeStore.js';
import MessageItem from '@/components/chat/MessageItem.vue';
import LoaderIndicator from '@/components/chat/LoaderIndicator.vue';

const chatStore = useChatStore();
const workspaceStore = useWorkspaceStore();
const themeStore = useThemeStore();
const localeStore = useLocaleStore();

const scrollContainer = ref(null);
const topTrigger = ref(null);
const bottomAnchor = ref(null);
const isAtBottom = ref(true);
let observer = null;

const chat_history = computed(() => chatStore.chat_history);

const showLoader = computed(() => {
  if (!chatStore.isStreaming || chat_history.value.length === 0) return false;
  const lastMsg = chat_history.value[chat_history.value.length - 1];
  return lastMsg.role === 'user' || (lastMsg.role === 'assistant' && !lastMsg.content);
});

const scrollToBottom = (force = false) => {
  if (force || isAtBottom.value) {
    nextTick(() => {
      const container = scrollContainer.value;
      if (!container) return;
      // Скроллим ТОЛЬКО внутренний контейнер чата (scrollIntoView прокручивает внешнюю страницу Google Colab!)
      if (force) {
        container.scrollTo({ top: container.scrollHeight, behavior: 'smooth' });
      } else {
        container.scrollTop = container.scrollHeight;
      }
    });
  }
};

const handleScroll = () => {
  if (!scrollContainer.value) return;
  const { scrollTop, scrollHeight, clientHeight } = scrollContainer.value;
  isAtBottom.value = scrollHeight - scrollTop - clientHeight < 100;
};

const handleTogglePin = (msg) => {
  chatStore.toggleMessagePin(workspaceStore.currentWorkspaceId, msg);
};

const handleDelete = (msgId) => {
  chatStore.deleteMessage(workspaceStore.currentWorkspaceId, msgId);
};

const handleEdit = (msgId, content) => {
  chatStore.editMessage(workspaceStore.currentWorkspaceId, msgId, content);
};

const handleRegenerate = () => {
  chatStore.regenerateMessage(workspaceStore.currentWorkspaceId);
};

const handleExecuteFs = (msgId) => {
  chatStore.executeMessageFsTags(workspaceStore.currentWorkspaceId, msgId);
};

onMounted(() => {
  scrollToBottom();
  observer = new IntersectionObserver(async (entries) => {
    const entry = entries[0];
    if (
      entry.isIntersecting &&
      !chatStore.isLoadingHistory &&
      chatStore.hasMore &&
      chat_history.value.length > 0 &&
      workspaceStore.currentWorkspaceId
    ) {
      const container = scrollContainer.value;
      const oldHeight = container.scrollHeight;
      await chatStore.loadMessages(workspaceStore.currentWorkspaceId);
      nextTick(() => {
        container.scrollTop = container.scrollHeight - oldHeight;
      });
    }
  }, { threshold: 0.1 });

  if (topTrigger.value) {
    observer.observe(topTrigger.value);
  }
});

onUnmounted(() => {
  if (observer) observer.disconnect();
});

watch(() => chat_history.value, () => {
  if (!workspaceStore.targetMessageId) {
    scrollToBottom();
  }
}, { deep: true });

watch(
  () => workspaceStore.targetMessageId,
  (newId) => {
    if (newId) {
      const targetId = newId;
      workspaceStore.targetMessageId = null;
      setTimeout(() => {
        const container = scrollContainer.value;
        const element = document.getElementById(`message-${targetId}`);
        if (container && element) {
          const targetTop = element.offsetTop - Math.max(0, (container.clientHeight - element.clientHeight) / 2);
          container.scrollTo({ top: Math.max(0, targetTop), behavior: 'smooth' });
          element.classList.add('highlight-flash');
          setTimeout(() => {
            element.classList.remove('highlight-flash');
          }, 2000);
        }
      }, 150);
    }
  },
  { immediate: true }
);
</script>

<style scoped>
.custom-scrollbar::-webkit-scrollbar {
  width: 6px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: #313244;
  border-radius: 10px;
}
.custom-scrollbar::-webkit-scrollbar-thumb:hover {
  background: #45475a;
}
.fade-enter-active, .fade-leave-active {
  transition: opacity 0.3s ease;
}
.fade-enter-from, .fade-leave-to {
  opacity: 0;
}
</style>