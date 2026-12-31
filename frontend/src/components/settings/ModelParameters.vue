<template>
  <div class="flex flex-col gap-4 p-4 bg-surface/20 rounded-xl border border-borderLine/30">
    <div class="flex items-center gap-2 mb-1">
      <SlidersHorizontal class="w-4 h-4 text-accent" />
      <h3 class="text-xs font-bold uppercase tracking-wider text-text">{{ localeStore.t('settings.genParams') }}</h3>
    </div>

    <!-- Глубина контекста -->
    <div class="flex flex-col gap-2">
      <div class="flex justify-between items-center px-1">
        <label class="text-[11px] text-subtext/60">{{ localeStore.t('settings.historyDepth') }}</label>
        <span class="text-xs font-mono text-accent bg-accent/10 px-2 py-0.5 rounded">
          {{ (draft?.context_depth ?? 10) >= 100 ? 'All' : (draft?.context_depth || 10) + ' ' + localeStore.t('settings.msgSuffix') }}
        </span>
      </div>
      <input
        type="range"
        min="1"
        max="100"
        step="1"
        :value="draft?.context_depth || 10"
        @input="e => settingsStore.updateField('context_depth', parseInt(e.target.value))"
        class="w-full h-1.5 bg-crust rounded-lg appearance-none cursor-pointer accent-accent"
      />
      <p class="text-[9px] text-subtext/40 px-1 italic">{{ localeStore.t('settings.historyHelp') }}</p>
    </div>

    <!-- Temperature -->
    <div class="relative group flex flex-col gap-2">
      <div class="flex justify-between items-center px-1">
        <label class="flex items-center gap-1 text-[11px] text-subtext/70 cursor-help">
          <span>{{ localeStore.t('settings.temp') }}</span>
          <HelpCircle class="w-3 h-3 text-subtext/40 group-hover:text-accent transition-colors" />
        </label>
        <span class="text-xs font-mono text-accent bg-accent/10 px-2 py-0.5 rounded">
          {{ typeof draft?.temperature === 'number' ? draft.temperature.toFixed(2) : '0.70' }}
        </span>
      </div>
      <input
        type="range"
        min="0"
        max="2"
        step="0.05"
        :value="draft?.temperature ?? 0.7"
        @input="e => settingsStore.updateField('temperature', parseFloat(e.target.value))"
        class="w-full h-1.5 bg-crust rounded-lg appearance-none cursor-pointer accent-accent"
      />
      <div
        class="pointer-events-none opacity-0 group-hover:opacity-100 transition-opacity duration-150 absolute left-0 right-0 bottom-full mb-1.5 p-2.5 rounded-lg bg-mantle border border-borderLine/70 shadow-2xl text-[10px] leading-snug text-text z-50"
      >
        {{ localeStore.currentLang === 'ru'
          ? 'Случайность ответа: 0.0–0.3 — максимально точно (код, разбор ошибок); 0.7 — универсальный баланс; 1.0+ — более творчески.'
          : 'Randomness: 0.0–0.3 for deterministic code/analysis; 0.7 balanced; 1.0+ more creative.' }}
      </div>
    </div>

    <!-- Top P & Repeat Penalty -->
    <div class="grid grid-cols-2 gap-2">
      <div class="relative group flex flex-col gap-1">
        <label class="flex items-center gap-1 text-[10px] text-subtext/70 ml-1 cursor-help">
          <span>{{ localeStore.t('settings.topP') }}</span>
          <HelpCircle class="w-3 h-3 text-subtext/40 group-hover:text-accent flex-shrink-0" />
        </label>
        <input
          type="number"
          step="0.05"
          min="0"
          max="1"
          :value="draft?.top_p ?? 0.95"
          @input="e => { const v = parseFloat(e.target.value); if (Number.isFinite(v)) settingsStore.updateField('top_p', v); }"
          class="w-full bg-crust border border-borderLine/50 rounded-lg px-2.5 py-1.5 text-xs text-text font-mono outline-none"
        />
        <div
          class="pointer-events-none opacity-0 group-hover:opacity-100 transition-opacity duration-150 absolute left-0 bottom-full mb-1.5 w-56 p-2.5 rounded-lg bg-mantle border border-borderLine/70 shadow-2xl text-[10px] leading-snug text-text z-50"
        >
          {{ localeStore.currentLang === 'ru'
            ? 'Отсекает редкие маловероятные слова (0.95 = брать из топ-95% вариантов). Обычно лучше оставить 0.9–0.95.'
            : 'Nucleus sampling: keeps only the top probability mass of tokens (0.95 recommended).' }}
        </div>
      </div>

      <div class="relative group flex flex-col gap-1">
        <label class="flex items-center gap-1 text-[10px] text-subtext/70 ml-1 cursor-help">
          <span>{{ localeStore.t('settings.repeatPenalty') }}</span>
          <HelpCircle class="w-3 h-3 text-subtext/40 group-hover:text-accent flex-shrink-0" />
        </label>
        <input
          type="number"
          step="0.05"
          min="0.5"
          max="2"
          :value="draft?.repeat_penalty ?? 1.0"
          @input="e => { const v = parseFloat(e.target.value); if (Number.isFinite(v)) settingsStore.updateField('repeat_penalty', v); }"
          class="w-full bg-crust border border-borderLine/50 rounded-lg px-2.5 py-1.5 text-xs text-text font-mono outline-none"
        />
        <div
          class="pointer-events-none opacity-0 group-hover:opacity-100 transition-opacity duration-150 absolute right-0 bottom-full mb-1.5 w-56 p-2.5 rounded-lg bg-mantle border border-borderLine/70 shadow-2xl text-[10px] leading-snug text-text z-50"
        >
          {{ localeStore.currentLang === 'ru'
            ? 'Штраф за повторы. 1.0 = выключен (по умолчанию, рекомендуется для reasoning-моделей). 1.1–1.2 = если модель повторяет фразы.'
            : 'Repetition penalty. 1.0 = off (default, recommended for reasoning models). 1.1–1.2 if the model repeats phrases.' }}
        </div>
      </div>
    </div>

    <!-- Top K, Min P & Presence Penalty (против зацикливания Qwen3 / reasoning моделей) -->
    <div class="grid grid-cols-3 gap-2">
      <div class="relative group flex flex-col gap-1">
        <label class="flex items-center gap-0.5 text-[10px] text-subtext/70 ml-0.5 cursor-help">
          <span>Top K</span>
          <HelpCircle class="w-2.5 h-2.5 text-subtext/40 group-hover:text-accent flex-shrink-0" />
        </label>
        <input
          type="number"
          step="1"
          min="0"
          max="200"
          :value="draft?.top_k ?? 20"
          @input="e => { const v = parseInt(e.target.value); if (Number.isFinite(v)) settingsStore.updateField('top_k', v); }"
          class="w-full bg-crust border border-borderLine/50 rounded-lg px-2 py-1.5 text-xs text-text font-mono outline-none"
        />
        <div
          class="pointer-events-none opacity-0 group-hover:opacity-100 transition-opacity duration-150 absolute left-0 bottom-full mb-1.5 w-52 p-2 rounded-lg bg-mantle border border-borderLine/70 shadow-2xl text-[10px] leading-snug text-text z-50"
        >
          {{ localeStore.currentLang === 'ru'
            ? 'Ограничивает выбор N самыми вероятными токенами. Для Qwen3/Ornith рекомендуется 20.'
            : 'Limits sampling to top K tokens. 20 is recommended for Qwen3/reasoning models.' }}
        </div>
      </div>

      <div class="relative group flex flex-col gap-1">
        <label class="flex items-center gap-0.5 text-[10px] text-subtext/70 ml-0.5 cursor-help">
          <span>Min P</span>
          <HelpCircle class="w-2.5 h-2.5 text-subtext/40 group-hover:text-accent flex-shrink-0" />
        </label>
        <input
          type="number"
          step="0.01"
          min="0"
          max="1"
          :value="draft?.min_p ?? 0.0"
          @input="e => { const v = parseFloat(e.target.value); if (Number.isFinite(v)) settingsStore.updateField('min_p', v); }"
          class="w-full bg-crust border border-borderLine/50 rounded-lg px-2 py-1.5 text-xs text-text font-mono outline-none"
        />
        <div
          class="pointer-events-none opacity-0 group-hover:opacity-100 transition-opacity duration-150 absolute left-1/2 -translate-x-1/2 bottom-full mb-1.5 w-52 p-2 rounded-lg bg-mantle border border-borderLine/70 shadow-2xl text-[10px] leading-snug text-text z-50"
        >
          {{ localeStore.currentLang === 'ru'
            ? 'Порог вероятности относительно лучшего токена (0.0 — выключен).'
            : 'Minimum probability relative to top token (0.0 = disabled).' }}
        </div>
      </div>

      <div class="relative group flex flex-col gap-1">
        <label class="flex items-center gap-0.5 text-[10px] text-subtext/70 ml-0.5 cursor-help">
          <span class="truncate">Presence</span>
          <HelpCircle class="w-2.5 h-2.5 text-subtext/40 group-hover:text-accent flex-shrink-0" />
        </label>
        <input
          type="number"
          step="0.1"
          min="0"
          max="2"
          :value="draft?.presence_penalty ?? 1.5"
          @input="e => { const v = parseFloat(e.target.value); if (Number.isFinite(v)) settingsStore.updateField('presence_penalty', v); }"
          class="w-full bg-crust border border-borderLine/50 rounded-lg px-2 py-1.5 text-xs text-text font-mono outline-none"
        />
        <div
          class="pointer-events-none opacity-0 group-hover:opacity-100 transition-opacity duration-150 absolute right-0 bottom-full mb-1.5 w-56 p-2 rounded-lg bg-mantle border border-borderLine/70 shadow-2xl text-[10px] leading-snug text-text z-50"
        >
          {{ localeStore.currentLang === 'ru'
            ? 'Штраф за уже встречавшиеся токены (presence_penalty). 1.5 резко снижает зацикливания в мыслях у Qwen3/Ornith.'
            : 'Penalty for already-present tokens. 1.5 strongly reduces reasoning loops on Qwen3 models.' }}
        </div>
      </div>
    </div>

    <!-- Уровень размышлений -->
    <div class="relative group flex flex-col gap-1.5">
      <div class="flex items-center justify-between ml-1">
        <label class="flex items-center gap-1 text-[11px] text-subtext/70 cursor-help">
          <span>{{ localeStore.t('settings.thinkingLevel') }}</span>
          <HelpCircle class="w-3 h-3 text-subtext/40 group-hover:text-accent transition-colors" />
        </label>
      </div>
      <select
        :value="draft?.thinking_level || 'auto'"
        @change="e => settingsStore.updateField('thinking_level', e.target.value)"
        class="w-full bg-crust border border-borderLine/50 rounded-lg px-2.5 py-1.5 text-xs text-text outline-none focus:border-accent/50 cursor-pointer"
      >
        <option value="auto">{{ localeStore.t('settings.thinkingAuto') }}</option>
        <option value="off">{{ localeStore.t('settings.thinkingOff') }}</option>
        <option value="low">{{ localeStore.t('settings.thinkingLow') }}</option>
        <option value="medium">{{ localeStore.t('settings.thinkingMedium') }}</option>
        <option value="high">{{ localeStore.t('settings.thinkingHigh') }}</option>
      </select>
      <div
        class="pointer-events-none opacity-0 group-hover:opacity-100 transition-opacity duration-150 absolute left-0 right-0 bottom-full mb-1.5 p-2.5 rounded-lg bg-mantle border border-borderLine/70 shadow-2xl text-[10px] leading-snug text-text z-50"
      >
        {{ localeStore.t('settings.thinkingLevelHelp') }}
      </div>
    </div>

    <!-- Max Tokens -->
    <div class="flex flex-col gap-1.5">
      <div class="flex justify-between items-center ml-1">
        <label class="text-[11px] text-subtext/60">{{ localeStore.t('settings.maxOutput') }}</label>
        <span class="text-[9px] text-subtext/30 uppercase">Max Output</span>
      </div>
      <input
        type="number"
        v-model.number="draft.max_output_tokens"
        @input="e => settingsStore.updateField('max_output_tokens', parseInt(e.target.value) || 65536)"
        class="w-full bg-crust border border-borderLine/50 rounded-lg px-3 py-1.5 text-sm text-text font-mono focus:border-accent/50 outline-none"
      />
      <p class="text-[9px] text-subtext/40 px-1 italic">{{ localeStore.t('settings.maxOutputHelp') }}</p>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue';
import { HelpCircle, SlidersHorizontal } from 'lucide-vue-next';
import { useSettingsStore } from '@/stores/settingsStore.js';
import { useLocaleStore } from '@/stores/localeStore.js';

const settingsStore = useSettingsStore();
const localeStore = useLocaleStore();
const draft = computed(() => settingsStore.draftSettings);
</script>