<template>
  <div class="flex flex-col gap-3 p-4 bg-surface/20 rounded-xl border border-borderLine/30">
    <div class="flex items-center justify-between">
      <div class="flex items-center gap-2">
        <HardDrive class="w-4 h-4 text-accent" />
        <h3 class="text-xs font-bold uppercase tracking-wider text-text">{{ localeStore.t('settings.driveTitle') }}</h3>
      </div>
      <span
        class="text-[9px] font-bold px-2 py-0.5 rounded-full uppercase border"
        :class="drive.connected
          ? 'bg-green-500/15 text-green-400 border-green-500/30'
          : 'bg-surface text-subtext/70 border-borderLine/40'"
      >
        {{ drive.connected ? localeStore.t('settings.driveConnected') : localeStore.t('settings.driveLocal') }}
      </span>
    </div>

    <div class="text-[10px] font-mono text-subtext/60 bg-crust/50 px-2.5 py-1.5 rounded-lg border border-borderLine/20 truncate" :title="drive.active_storage_path">
      {{ drive.active_storage_path || 'backend/data' }}
    </div>

    <div v-if="!drive.connected" class="flex flex-col gap-2">
      <label class="text-[10px] text-subtext/60 ml-1">{{ localeStore.t('settings.driveRootLabel') }}</label>
      <input
        v-model="driveRootInput"
        type="text"
        placeholder="/content/drive/MyDrive"
        class="w-full bg-crust border border-borderLine/50 rounded-lg px-2.5 py-1.5 text-xs font-mono text-text focus:border-accent/50 outline-none"
      />
      <label class="flex items-center gap-2 text-[10px] text-subtext/70 cursor-pointer select-none px-1">
        <input type="checkbox" v-model="migrateLocal" class="w-3 h-3 accent-accent rounded" />
        <span>{{ localeStore.currentLang === 'ru' ? 'Перенести локальные диалоги, если папка пуста' : 'Migrate local dialogs if folder is empty' }}</span>
      </label>
      <button
        @click="handleConnect"
        :disabled="isBusy"
        class="w-full py-2 px-3 rounded-lg bg-accent text-crust text-xs font-bold hover:opacity-90 active:scale-[0.98] transition-all flex items-center justify-center gap-2 disabled:opacity-50"
      >
        <Loader2 v-if="isBusy" class="w-3.5 h-3.5 animate-spin" />
        <Cloud v-else class="w-3.5 h-3.5" />
        {{ localeStore.t('settings.driveConnectBtn') }}
      </button>
    </div>

    <div v-else class="flex flex-col gap-2">
      <button
        @click="handleDisconnect"
        :disabled="isBusy"
        class="w-full py-1.5 px-3 rounded-lg bg-surface hover:bg-red-500/15 text-subtext hover:text-red-400 border border-borderLine/40 text-xs font-semibold transition-all flex items-center justify-center gap-2"
      >
        <Unplug class="w-3.5 h-3.5" />
        {{ localeStore.t('settings.driveDisconnectBtn') }}
      </button>
    </div>

    <div v-if="statusMsg" class="text-[10px] px-2 py-1 rounded border" :class="isError ? 'bg-red-500/10 border-red-500/30 text-red-400' : 'bg-green-500/10 border-green-500/30 text-green-400'">
      {{ statusMsg }}
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue';
import { Cloud, HardDrive, Loader2, Unplug } from 'lucide-vue-next';
import { useWorkspaceStore } from '@/stores/workspaceStore.js';
import { useLocaleStore } from '@/stores/localeStore.js';

const workspaceStore = useWorkspaceStore();
const localeStore = useLocaleStore();

const drive = computed(() => workspaceStore.driveStatus);
const driveRootInput = ref('/content/drive/MyDrive');
const migrateLocal = ref(true);
const isBusy = ref(false);
const statusMsg = ref('');
const isError = ref(false);

onMounted(async () => {
  await workspaceStore.fetchDriveStatus();
  if (workspaceStore.driveStatus?.drive_root) {
    driveRootInput.value = workspaceStore.driveStatus.drive_root;
  }
});

const handleConnect = async () => {
  isBusy.value = true;
  statusMsg.value = '';
  isError.value = false;
  try {
    const res = await workspaceStore.connectGoogleDrive(driveRootInput.value, migrateLocal.value);
    statusMsg.value = res.found_existing
      ? (localeStore.currentLang === 'ru'
        ? `Найдена папка live-chat-colab (диалогов: ${res.dialogs_count}). Конфигурация загружена.`
        : `Found existing live-chat-colab (${res.dialogs_count} dialogs). Config loaded.`)
      : (localeStore.currentLang === 'ru'
        ? 'Создана папка live-chat-colab на Google Диске.'
        : 'Created live-chat-colab folder on Google Drive.');
  } catch (err) {
    isError.value = true;
    statusMsg.value = err.response?.data?.detail || err.message;
  } finally {
    isBusy.value = false;
  }
};

const handleDisconnect = async () => {
  isBusy.value = true;
  statusMsg.value = '';
  isError.value = false;
  try {
    await workspaceStore.disconnectGoogleDrive();
    statusMsg.value = localeStore.currentLang === 'ru' ? 'Переключено на локальное хранилище VM.' : 'Switched to local VM storage.';
  } catch (err) {
    isError.value = true;
    statusMsg.value = err.response?.data?.detail || err.message;
  } finally {
    isBusy.value = false;
  }
};
</script>
