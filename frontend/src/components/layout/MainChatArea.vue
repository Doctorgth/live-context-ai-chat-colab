<template>
  <main class="flex-1 flex flex-col bg-base relative overflow-hidden h-full">

    <!-- Состояние, когда диалог выбран -->
    <template v-if="workspaceStore.currentWorkspaceId">
      <ChatHeader />
      <MessageList />

      <div class="flex flex-col">
        <div class="px-4">
          <PinnedMessagesDrawer />
        </div>
        <ChatInputArea />
      </div>
    </template>

    <!-- Состояние "Пустой экран" (Welcome screen) -->
    <template v-else>
      <div class="flex-1 flex flex-col items-center justify-center p-12 text-center bg-base">
        <div class="relative mb-8">
          <div class="absolute inset-0 bg-accent/20 blur-3xl rounded-full"></div>
          <div class="relative w-24 h-24 rounded-3xl bg-surface flex items-center justify-center border border-borderLine/50 shadow-2xl">
            <Layout class="w-12 h-12 text-accent" />
          </div>
        </div>

        <h2 class="text-2xl font-black text-text mb-3 tracking-tight">{{ localeStore.t('chat.welcomeTitle') }}</h2>
        <p class="text-subtext/60 max-w-md leading-relaxed text-sm">
          {{ localeStore.t('chat.welcomeSub') }}
        </p>

        <div class="mt-10 grid grid-cols-1 sm:grid-cols-3 gap-4 w-full max-w-2xl">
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
    </template>
  </main>
</template>

<script setup>
import { Brain, Cloud, Layout, Sparkles } from 'lucide-vue-next';
import { useWorkspaceStore } from '@/stores/workspaceStore.js';
import { useLocaleStore } from '@/stores/localeStore.js';
import ChatHeader from '@/components/chat/ChatHeader.vue';
import MessageList from '@/components/chat/MessageList.vue';
import ChatInputArea from '@/components/chat/ChatInputArea.vue';
import PinnedMessagesDrawer from '@/components/chat/PinnedMessagesDrawer.vue';

const workspaceStore = useWorkspaceStore();
const localeStore = useLocaleStore();
</script>

<style scoped>
main {
  animation: fade-in 0.4s ease-out;
}

@keyframes fade-in {
  from { opacity: 0; transform: translateY(5px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>