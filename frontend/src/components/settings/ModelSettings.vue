<template>
  <div class="flex flex-col gap-4 p-4 bg-surface/20 rounded-xl border border-borderLine/30">
    <div class="flex items-center justify-between">
      <div class="flex items-center gap-2">
        <Cpu class="w-4 h-4 text-accent" />
        <h3 class="text-xs font-bold uppercase tracking-wider text-text">{{ localeStore.t('settings.modelTitle') }}</h3>
      </div>
      <span
        class="text-[9px] font-bold px-2 py-0.5 rounded-full border truncate max-w-[110px]"
        :class="modelStatus.loaded
          ? 'bg-green-500/15 text-green-400 border-green-500/30'
          : (modelStatus.mock_mode ? 'bg-amber-500/15 text-amber-400 border-amber-500/30' : 'bg-surface text-subtext/60 border-borderLine/40')"
        :title="modelStatus.loaded_model_name || ''"
      >
        {{ modelStatus.loaded ? modelStatus.loaded_model_name : (modelStatus.mock_mode ? 'Mock LLM' : 'Offline') }}
      </span>
    </div>

    <!-- Кнопка вызова понятной шпаргалки -->
    <button
      @click="showHelpModal = true"
      class="w-full py-1.5 px-3 rounded-lg bg-accent/10 hover:bg-accent/20 border border-accent/30 text-accent text-xs font-semibold flex items-center justify-center gap-2 transition-all active:scale-[0.98]"
    >
      <BookOpen class="w-3.5 h-3.5" />
      <span>{{ localeStore.t('settings.modelHelpCheatSheetBtn') }}</span>
    </button>

    <!-- Готовые пресеты контекста в 1 клик -->
    <div class="flex flex-col gap-1.5 p-2 bg-crust/50 rounded-lg border border-borderLine/20">
      <div class="flex items-center justify-between px-1">
        <span class="text-[10px] text-subtext/60 font-semibold">{{ localeStore.t('settings.presetLabel') }}</span>
        <span class="text-[9px] text-subtext/40 font-mono" :title="localeStore.currentLang === 'ru' ? 'Общие настройки модели сразу сохраняются в config.json' : 'Global model settings auto-save to config.json'">
          {{ localeStore.currentLang === 'ru' ? 'авто → config.json' : 'auto → config.json' }}
        </span>
      </div>
      <div class="grid grid-cols-3 gap-1">
        <button
          type="button"
          @click="applyPreset(8192, 'f16', true)"
          class="py-1 px-1.5 rounded text-[10px] font-bold transition-all border border-borderLine/30"
          :class="nCtx === 8192 ? 'bg-accent text-crust' : 'bg-surface/50 text-subtext hover:text-text'"
        >
          {{ localeStore.t('settings.preset8k') }}
        </button>
        <button
          type="button"
          @click="applyPreset(32768, 'q8_0', true)"
          class="py-1 px-1.5 rounded text-[10px] font-bold transition-all border border-borderLine/30"
          :class="nCtx === 32768 ? 'bg-accent text-crust' : 'bg-surface/50 text-subtext hover:text-text'"
        >
          {{ localeStore.t('settings.preset32k') }}
        </button>
        <button
          type="button"
          @click="applyPreset(131072, 'q8_0', true)"
          class="py-1 px-1.5 rounded text-[10px] font-bold transition-all border border-borderLine/30"
          :class="nCtx === 131072 ? 'bg-accent text-crust' : 'bg-surface/50 text-subtext hover:text-text'"
        >
          {{ localeStore.t('settings.preset128k') }}
        </button>
      </div>
    </div>

    <!-- Переключатель режима: Прямая ссылка HF / Модель на диске -->
    <div class="grid grid-cols-2 gap-1 p-1 bg-crust rounded-lg border border-borderLine/20">
      <button
        @click="switchMode('hf_url')"
        class="py-1.5 px-2 text-[11px] font-bold rounded-md transition-all"
        :class="localMode === 'hf_url' ? 'bg-accent text-crust shadow-sm' : 'text-subtext hover:text-text'"
      >
        {{ localeStore.t('settings.modelModeUrl') }}
      </button>
      <button
        @click="switchMode('disk_path')"
        class="py-1.5 px-2 text-[11px] font-bold rounded-md transition-all"
        :class="localMode === 'disk_path' ? 'bg-accent text-crust shadow-sm' : 'text-subtext hover:text-text'"
      >
        {{ localeStore.t('settings.modelModeDisk') }}
      </button>
    </div>

    <!-- Режим 1: Прямая ссылка HuggingFace -->
    <div v-if="localMode === 'hf_url'" class="flex flex-col gap-2.5">
      <label class="text-[10px] text-subtext/70 ml-1">{{ localeStore.t('settings.hfUrlLabel') }}</label>
      <input
        v-model="hfUrl"
        @blur="saveConfigField({ hf_model_url: hfUrl })"
        type="text"
        placeholder="https://huggingface.co/.../resolve/main/model.gguf"
        class="w-full bg-crust border border-borderLine/50 rounded-lg px-2.5 py-2 text-xs font-mono text-text focus:border-accent/50 outline-none"
      />

      <div class="flex gap-2">
        <button
          v-if="!isDownloading"
          @click="handleDownload"
          :disabled="!hfUrl.trim()"
          class="flex-1 py-2 px-3 rounded-lg bg-accent text-crust text-xs font-bold hover:opacity-90 active:scale-[0.98] transition-all flex items-center justify-center gap-1.5 disabled:opacity-40"
        >
          <Download class="w-3.5 h-3.5" />
          {{ localeStore.t('settings.hfDownloadBtn') }}
        </button>
        <button
          v-else
          @click="handleCancelDownload"
          class="flex-1 py-2 px-3 rounded-lg bg-red-500/20 text-red-400 border border-red-500/30 text-xs font-bold hover:bg-red-500/30 transition-all flex items-center justify-center gap-1.5"
        >
          <X class="w-3.5 h-3.5" />
          {{ localeStore.t('settings.hfCancelBtn') }}
        </button>
      </div>

      <!-- Прогресс загрузки -->
      <div v-if="dl.status !== 'idle'" class="p-2.5 bg-crust/60 rounded-lg border border-borderLine/30 flex flex-col gap-1.5">
        <div class="flex items-center justify-between text-[10px] font-mono">
          <span class="truncate text-text font-semibold max-w-[160px]" :title="dl.filename">{{ dl.filename }}</span>
          <span class="text-accent font-bold">{{ dl.percent.toFixed(1) }}%</span>
        </div>
        <div class="w-full h-1.5 bg-surface rounded-full overflow-hidden">
          <div
            class="h-full transition-all duration-300"
            :class="dl.status === 'error' ? 'bg-red-500' : (dl.status === 'completed' ? 'bg-green-500' : 'bg-accent')"
            :style="{ width: `${Math.min(100, dl.percent)}%` }"
          ></div>
        </div>
        <div class="flex items-center justify-between text-[9px] text-subtext/60 font-mono">
          <span>{{ formatMb(dl.downloaded_bytes) }} / {{ dl.total_bytes ? formatMb(dl.total_bytes) : '?' }} MB</span>
          <span v-if="dl.status === 'downloading'">{{ dl.speed_mb_s }} MB/s</span>
          <span v-else-if="dl.status === 'completed'" class="text-green-400 font-bold">Готово</span>
          <span v-else-if="dl.status === 'error'" class="text-red-400 truncate">{{ dl.error }}</span>
          <span v-else class="text-amber-400">{{ dl.status }}</span>
        </div>
      </div>

      <!-- Скачанные в VM модели -->
      <div v-if="modelStatus.vm_models && modelStatus.vm_models.length > 0" class="flex flex-col gap-1.5 pt-1">
        <span class="text-[10px] text-subtext/60 ml-1">{{ localeStore.currentLang === 'ru' ? 'Скачано в виртуалке (models/):' : 'Downloaded in VM (models/):' }}</span>
        <div
          v-for="m in modelStatus.vm_models"
          :key="m.path"
          class="flex items-center justify-between gap-2 px-2.5 py-1.5 bg-crust/50 border border-borderLine/20 rounded-lg text-[10px]"
        >
          <div class="min-w-0 flex-1">
            <div class="font-mono text-text truncate" :title="m.name">{{ m.name }}</div>
            <div class="text-[9px] text-subtext/50">{{ m.size_mb }} MB</div>
          </div>
          <button
            @click="handleLoad(m.path)"
            :disabled="isLoadingModel"
            class="px-2 py-1 rounded bg-accent/15 text-accent hover:bg-accent hover:text-crust font-bold transition-colors flex-shrink-0"
          >
            {{ modelStatus.loaded_model_path === m.path ? 'Reload' : 'Load' }}
          </button>
        </div>
      </div>

      <p class="text-[9px] text-subtext/40 px-1 italic leading-tight">
        {{ localeStore.currentLang === 'ru'
          ? '* Модель скачивается в локальную папку VM (backend/models). При перезапуске Colab перекачайте её по сохраненной ссылке.'
          : '* Model is saved in VM local folder (backend/models). Re-download via saved URL after Colab restart.' }}
      </p>
    </div>

    <!-- Режим 2: Модель на диске -->
    <div v-else class="flex flex-col gap-2.5">
      <label class="text-[10px] text-subtext/70 ml-1">{{ localeStore.t('settings.diskPathLabel') }}</label>
      <div class="flex gap-1.5">
        <input
          v-model="diskPath"
          @blur="saveConfigField({ disk_model_path: diskPath })"
          type="text"
          placeholder="/content/drive/MyDrive/models/model.gguf"
          class="flex-1 bg-crust border border-borderLine/50 rounded-lg px-2.5 py-1.5 text-xs font-mono text-text focus:border-accent/50 outline-none min-w-0"
        />
        <button
          @click="showPicker = true"
          class="px-2.5 py-1.5 bg-surface hover:bg-accent hover:text-crust border border-borderLine/50 rounded-lg text-[11px] font-bold text-text transition-all flex-shrink-0"
        >
          {{ localeStore.t('settings.browseBtn') }}
        </button>
      </div>

      <button
        @click="handleLoad(diskPath)"
        :disabled="!diskPath.trim() || isLoadingModel"
        class="w-full py-2 px-3 rounded-lg bg-accent text-crust text-xs font-bold hover:opacity-90 active:scale-[0.98] transition-all flex items-center justify-center gap-2 disabled:opacity-40"
      >
        <Loader2 v-if="isLoadingModel" class="w-3.5 h-3.5 animate-spin" />
        <Play v-else class="w-3.5 h-3.5" />
        {{ localeStore.t('settings.loadModelBtn') }}
      </button>
    </div>

    <!-- Параметры загрузки модели (n_ctx, n_gpu_layers, KV Cache Quantization, Flash Attention) -->
    <div class="flex flex-col gap-2.5 pt-2 border-t border-borderLine/10">
      <div class="grid grid-cols-2 gap-2">
        <!-- Поле n_ctx с быстрыми пресетами -->
        <div class="relative group flex flex-col gap-1">
          <div class="flex items-center justify-between">
            <label class="flex items-center gap-1 text-[10px] text-subtext/70 font-semibold cursor-help">
              <span>{{ localeStore.currentLang === 'ru' ? 'Контекст (n_ctx)' : 'Context (n_ctx)' }}</span>
              <HelpCircle class="w-3 h-3 text-subtext/40 group-hover:text-accent flex-shrink-0" />
            </label>
            <button
              type="button"
              @click="nCtx = 131072; saveConfigField({ n_ctx: 131072 })"
              class="text-[9px] font-mono text-accent hover:underline font-bold"
              title="Выставить 128k токенов (131072)"
            >
              128k
            </button>
          </div>
          <input
            v-model.number="nCtx"
            @change="saveConfigField({ n_ctx: nCtx })"
            type="number"
            step="4096"
            min="1024"
            class="w-full bg-crust border border-borderLine/50 rounded px-2 py-1 text-xs font-mono text-text outline-none focus:border-accent/50"
          />
          <div
            class="pointer-events-none opacity-0 group-hover:opacity-100 transition-opacity duration-150 absolute left-0 bottom-full mb-1.5 w-56 p-2.5 rounded-lg bg-mantle border border-borderLine/70 shadow-2xl text-[10px] leading-snug text-text z-50"
          >
            {{ localeStore.currentLang === 'ru'
              ? 'Размер окна контекста в токенах. Для 100k+ токенов включите квантование кэша Q4_0 и Flash Attention ниже — это сожмёт кэш в 4 раза и позволит держать 100k–128k в 15 ГБ VRAM Colab T4.'
              : 'Context window in tokens. For 100k+ tokens, enable Q4_0 KV cache quantization and Flash Attention below to fit 100k-128k into 15GB VRAM.' }}
          </div>
        </div>

        <!-- Поле n_gpu_layers -->
        <div class="relative group flex flex-col gap-1">
          <label class="flex items-center gap-1 text-[10px] text-subtext/70 font-semibold cursor-help">
            <span>{{ localeStore.currentLang === 'ru' ? 'Слои GPU' : 'GPU layers' }}</span>
            <HelpCircle class="w-3 h-3 text-subtext/40 group-hover:text-accent flex-shrink-0" />
          </label>
          <input
            v-model.number="nGpuLayers"
            @change="saveConfigField({ n_gpu_layers: nGpuLayers })"
            type="number"
            min="-1"
            class="w-full bg-crust border border-borderLine/50 rounded px-2 py-1 text-xs font-mono text-text outline-none focus:border-accent/50"
          />
          <div
            class="pointer-events-none opacity-0 group-hover:opacity-100 transition-opacity duration-150 absolute right-0 bottom-full mb-1.5 w-56 p-2.5 rounded-lg bg-mantle border border-borderLine/70 shadow-2xl text-[10px] leading-snug text-text z-50"
          >
            {{ localeStore.currentLang === 'ru'
              ? 'Сколько слоёв модели выгрузить на видеокарту. -1 = все на GPU (максимальная скорость). 0 = только CPU (медленно).'
              : 'Layers offloaded to GPU. -1 = all on GPU (fastest). 0 = CPU only (slow).' }}
          </div>
        </div>
      </div>

      <!-- Квантование KV-кэша и Flash Attention для 100k+ контекста -->
      <div class="grid grid-cols-2 gap-2 pt-1">
        <!-- Квантование кэша (FP16 / Q8_0 / Q4_0) -->
        <div class="relative group flex flex-col gap-1">
          <label class="flex items-center gap-1 text-[10px] text-subtext/70 font-semibold cursor-help">
            <span>{{ localeStore.currentLang === 'ru' ? 'Кэш контекста' : 'KV Cache' }}</span>
            <HelpCircle class="w-3 h-3 text-subtext/40 group-hover:text-accent flex-shrink-0" />
          </label>
          <select
            v-model="cacheType"
            @change="saveConfigField({ cache_type: cacheType })"
            class="w-full bg-crust border border-borderLine/50 rounded px-2 py-1 text-xs font-mono text-text outline-none focus:border-accent/50 cursor-pointer"
          >
            <option value="q8_0">Q8_0 (рекомендуется)</option>
            <option value="f16">FP16 (макс. точность)</option>
            <option value="q4_0">Q4_0 (риск искажений)</option>
          </select>
          <div
            class="pointer-events-none opacity-0 group-hover:opacity-100 transition-opacity duration-150 absolute left-0 bottom-full mb-1.5 w-56 p-2.5 rounded-lg bg-mantle border border-borderLine/70 shadow-2xl text-[10px] leading-snug text-text z-50"
          >
            {{ localeStore.currentLang === 'ru'
              ? 'Квантование памяти внимания (KV Cache). Q8_0 рекомендуется: сохраняет качество ответов и экономит VRAM вдвое. Q4_0 экономит ещё больше, но на некоторых моделях (напр. Qwen) может обрывать слова.'
              : 'Attention KV Cache quantization. Q8_0 is recommended (high quality, 2x smaller). Q4_0 saves more VRAM but may degrade or truncate outputs on some models.' }}
          </div>
        </div>

        <!-- Flash Attention -->
        <div class="relative group flex flex-col justify-end">
          <label class="flex items-center justify-between gap-1.5 p-1.5 bg-crust rounded border border-borderLine/50 cursor-pointer select-none">
            <span class="text-[10px] font-semibold text-text truncate">Flash Attn</span>
            <input
              type="checkbox"
              v-model="flashAttn"
              @change="saveConfigField({ flash_attn: flashAttn })"
              class="w-3.5 h-3.5 accent-accent rounded cursor-pointer flex-shrink-0"
            />
          </label>
          <div
            class="pointer-events-none opacity-0 group-hover:opacity-100 transition-opacity duration-150 absolute right-0 bottom-full mb-1.5 w-56 p-2.5 rounded-lg bg-mantle border border-borderLine/70 shadow-2xl text-[10px] leading-snug text-text z-50"
          >
            {{ localeStore.currentLang === 'ru'
              ? 'Аппаратное ускорение внимания. Снижает квадратичный расход памяти на длинных текстах и повышает скорость генерации.'
              : 'Hardware-accelerated attention. Reduces VRAM usage and speeds up generation on long contexts.' }}
          </div>
        </div>
      </div>
    </div>

    <button
      v-if="modelStatus.loaded"
      @click="handleUnload"
      class="w-full py-1.5 px-3 rounded-lg bg-surface hover:bg-red-500/15 text-subtext hover:text-red-400 border border-borderLine/40 text-[11px] font-semibold transition-all"
    >
      {{ localeStore.t('settings.unloadModelBtn') }} ({{ modelStatus.loaded_model_name }})
    </button>

    <!-- Уведомление об автоподстройке памяти (Auto-fit VRAM -> RAM) -->
    <div
      v-if="modelStatus.fallback_info && modelStatus.fallback_info.applied"
      class="p-2.5 bg-amber-500/10 border border-amber-500/30 rounded-lg text-[10px] text-amber-300 flex items-start gap-2 animate-in fade-in duration-200"
    >
      <AlertTriangle class="w-4 h-4 flex-shrink-0 text-amber-400 mt-0.5" />
      <div class="flex flex-col gap-1 leading-snug">
        <span class="font-bold text-text uppercase tracking-wide">
          {{ localeStore.currentLang === 'ru' ? 'Память автоподстроена под устройство' : 'Memory auto-fitted to device' }}
        </span>
        <p>{{ modelStatus.fallback_info.message }}</p>
        <div class="flex items-center gap-2 font-mono text-[9px] text-subtext/70 mt-0.5">
          <span>Кэш: <strong class="text-text">{{ modelStatus.fallback_info.kqv_in_ram ? 'ОЗУ (RAM)' : 'VRAM' }}</strong></span>
          <span>•</span>
          <span>Слои GPU: <strong class="text-text">{{ modelStatus.fallback_info.effective_layers }}</strong></span>
          <span>•</span>
          <span>Окно: <strong class="text-text">{{ modelStatus.fallback_info.effective_n_ctx }}</strong></span>
        </div>
      </div>
    </div>

    <!-- Режим предпросмотра (Mock LLM) -->
    <div class="pt-2 border-t border-borderLine/10 flex flex-col gap-1">
      <label class="flex items-center justify-between cursor-pointer select-none">
        <span class="text-[11px] text-subtext/80 font-medium">{{ localeStore.t('settings.mockModeLabel') }}</span>
        <input
          type="checkbox"
          :checked="modelStatus.mock_mode"
          @change="e => saveConfigField({ mock_mode: e.target.checked })"
          class="w-3.5 h-3.5 accent-accent rounded cursor-pointer"
        />
      </label>
      <p class="text-[9px] text-subtext/40 leading-tight">{{ localeStore.t('settings.mockModeHelp') }}</p>
    </div>

    <div v-if="feedbackMsg" class="text-[10px] px-2.5 py-1.5 rounded border" :class="feedbackError ? 'bg-red-500/10 border-red-500/30 text-red-400' : 'bg-green-500/10 border-green-500/30 text-green-400'">
      {{ feedbackMsg }}
    </div>

    <!-- Модалка выбора файла с диска -->
    <FileExplorerModal
      v-if="showPicker"
      @close="showPicker = false"
      @select="onFilePicked"
    />

    <!-- Шпаргалка для новичков -->
    <ModelHelpModal
      v-if="showHelpModal"
      @close="showHelpModal = false"
    />
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue';
import { AlertTriangle, BookOpen, Cpu, Download, HelpCircle, Loader2, Play, X } from 'lucide-vue-next';
import { useWorkspaceStore } from '@/stores/workspaceStore.js';
import { useLocaleStore } from '@/stores/localeStore.js';
import * as modelApi from '@/api/models.js';
import FileExplorerModal from '@/components/settings/FileExplorerModal.vue';
import ModelHelpModal from '@/components/settings/ModelHelpModal.vue';

const workspaceStore = useWorkspaceStore();
const localeStore = useLocaleStore();

const modelStatus = computed(() => workspaceStore.modelStatus);
const dl = computed(() => modelStatus.value.download || { status: 'idle', percent: 0, downloaded_bytes: 0, total_bytes: 0, speed_mb_s: 0 });
const isDownloading = computed(() => dl.value.status === 'downloading');

const localMode = ref('hf_url');
const hfUrl = ref('');
const diskPath = ref('');
const nCtx = ref(131072);
const nGpuLayers = ref(-1);
const flashAttn = ref(true);
const cacheType = ref('q8_0');
const isLoadingModel = ref(false);
const showPicker = ref(false);
const showHelpModal = ref(false);
const feedbackMsg = ref('');
const feedbackError = ref(false);

const applyPreset = async (ctx, cache, fa) => {
  nCtx.value = ctx;
  cacheType.value = cache;
  flashAttn.value = fa;
  await saveConfigField({ n_ctx: ctx, cache_type: cache, flash_attn: fa });
};

let pollTimer = null;

watch(modelStatus, (val) => {
  if (!val) return;
  localMode.value = val.model_mode || 'hf_url';
  if (!hfUrl.value && val.hf_model_url) hfUrl.value = val.hf_model_url;
  if (!diskPath.value && val.disk_model_path) diskPath.value = val.disk_model_path;
  nCtx.value = val.n_ctx ?? 131072;
  nGpuLayers.value = val.n_gpu_layers ?? -1;
  flashAttn.value = val.flash_attn ?? true;
  cacheType.value = val.cache_type || 'q8_0';
}, { immediate: true });

const formatMb = (bytes) => ((bytes || 0) / (1024 * 1024)).toFixed(1);

const startPolling = () => {
  if (pollTimer) return;
  pollTimer = setInterval(async () => {
    await workspaceStore.fetchModelStatus();
    if (workspaceStore.modelStatus.download?.status !== 'downloading') {
      stopPolling();
    }
  }, 500);
};

const stopPolling = () => {
  if (pollTimer) {
    clearInterval(pollTimer);
    pollTimer = null;
  }
};

onMounted(async () => {
  await workspaceStore.fetchModelStatus();
  hfUrl.value = workspaceStore.modelStatus.hf_model_url || '';
  diskPath.value = workspaceStore.modelStatus.disk_model_path || '';
  if (workspaceStore.modelStatus.download?.status === 'downloading') {
    startPolling();
  }
});

onUnmounted(() => {
  stopPolling();
});

const saveConfigField = async (patch) => {
  try {
    workspaceStore.modelStatus = await modelApi.updateModelConfig(patch);
  } catch (err) {
    console.error(err);
  }
};

const switchMode = async (mode) => {
  localMode.value = mode;
  await saveConfigField({ model_mode: mode });
};

const handleDownload = async () => {
  feedbackMsg.value = '';
  feedbackError.value = false;
  try {
    await modelApi.downloadModel(hfUrl.value);
    await workspaceStore.fetchModelStatus();
    startPolling();
  } catch (err) {
    feedbackError.value = true;
    feedbackMsg.value = err.response?.data?.detail || err.message;
  }
};

const handleCancelDownload = async () => {
  await modelApi.cancelModelDownload();
  await workspaceStore.fetchModelStatus();
  stopPolling();
};

const handleLoad = async (path) => {
  feedbackMsg.value = '';
  feedbackError.value = false;
  isLoadingModel.value = true;
  try {
    workspaceStore.modelStatus = await modelApi.loadModel(
      path,
      nCtx.value,
      nGpuLayers.value,
      flashAttn.value,
      cacheType.value,
      true, // autoFitMemory
    );
    const fb = workspaceStore.modelStatus?.fallback_info;
    if (fb && fb.applied) {
      feedbackMsg.value = localeStore.currentLang === 'ru'
        ? `Модель загружена с автоподстройкой памяти: контекст в ОЗУ (${fb.effective_n_ctx} токенов).`
        : `Model loaded with auto-fit: context placed in RAM (${fb.effective_n_ctx} tokens).`;
    } else {
      feedbackMsg.value = localeStore.currentLang === 'ru'
        ? `Модель загружена! Окно контекста: ${nCtx.value} токенов (${cacheType.value.toUpperCase()}) целиком в видеопамяти.`
        : `Model loaded! Context window: ${nCtx.value} tokens (${cacheType.value.toUpperCase()}) fully in VRAM.`;
    }
  } catch (err) {
    feedbackError.value = true;
    feedbackMsg.value = err.response?.data?.detail || err.message;
  } finally {
    isLoadingModel.value = false;
  }
};

const handleUnload = async () => {
  workspaceStore.modelStatus = await modelApi.unloadModel();
  feedbackMsg.value = '';
};

const onFilePicked = async (path) => {
  diskPath.value = path;
  showPicker.value = false;
  await saveConfigField({ model_mode: 'disk_path', disk_model_path: path });
};
</script>
