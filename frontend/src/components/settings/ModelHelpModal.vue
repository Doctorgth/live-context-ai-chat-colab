<template>
  <Teleport to="body">
    <div
      class="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-crust/80 backdrop-blur-sm select-none"
      @click.self="$emit('close')"
    >
      <div class="bg-mantle w-full max-w-2xl max-h-[85vh] rounded-2xl border border-borderLine shadow-2xl flex flex-col overflow-hidden animate-in fade-in zoom-in-95 duration-150">
        <!-- Шапка -->
        <div class="p-4 border-b border-borderLine/30 flex items-center justify-between bg-crust/40">
          <div class="flex items-center gap-2">
            <BookOpen class="w-5 h-5 text-accent" />
            <h2 class="text-sm font-bold uppercase tracking-wider text-text">
              {{ isRu ? 'Шпаргалка: Как выбрать и запустить модель' : 'Beginner Guide: Choosing and Running Models' }}
            </h2>
          </div>
          <button @click="$emit('close')" class="p-1 text-subtext hover:text-accent transition-colors">
            <X class="w-5 h-5" />
          </button>
        </div>

        <!-- Контент -->
        <div class="flex-1 overflow-y-auto p-5 custom-scrollbar text-xs text-subtext space-y-4 leading-relaxed select-text">
          <!-- 1. Формат ссылки с HuggingFace -->
          <div class="p-3.5 bg-crust/40 rounded-xl border border-borderLine/20 space-y-2.5">
            <h3 class="text-xs font-bold text-accent uppercase tracking-wider">
              {{ isRu ? 'Как должна выглядеть прямая ссылка с HuggingFace (.gguf)' : 'Example HuggingFace direct download URL (.gguf)' }}
            </h3>
            <p class="text-[11px]">
              {{ isRu
                ? 'Поддерживается формат .gguf. Найдите нужную модель на HuggingFace, откройте вкладку Files and versions, скопируйте прямую ссылку на файл (в ссылке должно быть /resolve/main/, а не /blob/main/; если вставить /blob/, приложение заменит его автоматически):'
                : 'Files in .gguf format are supported. Open the Files and versions tab on HuggingFace and copy the direct download link containing /resolve/main/ (links with /blob/main/ are converted automatically):' }}
            </p>
            <div class="space-y-2 text-[11px]">
              <div class="p-2.5 bg-mantle rounded-lg border border-borderLine/30 flex flex-col gap-1">
                <span class="text-[10px] font-bold text-text">
                  {{ isRu ? 'Шаблон ссылки:' : 'URL pattern:' }}
                </span>
                <code class="text-[10px] font-mono bg-crust p-1.5 rounded select-all text-accent/90 break-all">
                  https://huggingface.co/&lt;author&gt;/&lt;repo-name&gt;-GGUF/resolve/main/&lt;model-file&gt;.gguf
                </code>
              </div>

              <div class="p-2.5 bg-mantle rounded-lg border border-borderLine/30 flex flex-col gap-1">
                <span class="text-[10px] font-bold text-text">
                  {{ isRu ? 'Пример ссылки:' : 'Example URL:' }}
                </span>
                <code class="text-[10px] font-mono bg-crust p-1.5 rounded select-all text-accent/90 break-all">
                  https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct-GGUF/resolve/main/qwen2.5-coder-7b-instruct-q4_k_m.gguf
                </code>
              </div>
            </div>
            <p class="text-[10px] text-subtext/70">
              {{ isRu
                ? 'Указанные ссылки приведены исключительно как пример формата. Конкретную модель и уровень сжатия вы выбираете самостоятельно под доступную память.'
                : 'These links are shown only as format examples. Choose any model and quantization that fits your available memory.' }}
            </p>
          </div>

          <!-- 2. Как получить большой контекст (100k+) -->
          <div class="p-3.5 bg-crust/40 rounded-xl border border-borderLine/20 space-y-2">
            <h3 class="text-xs font-bold text-accent uppercase tracking-wider">
              {{ isRu ? 'Настройки большого контекста (n_ctx, кэш, Flash Attn)' : 'Long context settings (n_ctx, KV cache, Flash Attn)' }}
            </h3>
            <ol class="list-decimal list-inside space-y-1 pl-1 text-[11px]">
              <li>
                {{ isRu
                  ? 'Выберите один из готовых пресетов: 8k (Быстрый), 32k (Оптимум) или 128k (Максимум).'
                  : 'Pick a preset: 8k (Fast), 32k (Balanced) or 128k (Max).' }}
              </li>
              <li>
                {{ isRu
                  ? 'Пресет 128k выставляет n_ctx = 131072, сжатие кэша Q4_0 и Flash Attn — это заметно снижает расход видеопамяти.'
                  : 'The 128k preset sets n_ctx = 131072, Q4_0 KV cache quantization and Flash Attn to sharply reduce VRAM usage.' }}
              </li>
              <li>
                {{ isRu
                  ? 'Оставьте «Слои GPU» = -1, чтобы вычисления шли на видеокарте.'
                  : 'Keep GPU layers at -1 to run inference on the GPU.' }}
              </li>
            </ol>
          </div>

          <!-- 3. Автоподстройка VRAM / ОЗУ -->
          <div class="p-3.5 bg-crust/40 rounded-xl border border-borderLine/20 space-y-1.5 text-[11px]">
            <h3 class="text-xs font-bold text-accent uppercase tracking-wider">
              {{ isRu ? 'Если не хватает видеопамяти (VRAM)' : 'If VRAM is not enough' }}
            </h3>
            <ul class="list-disc list-inside space-y-1 text-subtext/80">
              <li>
                {{ isRu
                  ? 'При загрузке включена автоподстройка: если контекст не влезает в VRAM, кэш автоматически переносится в ОЗУ (RAM), а модель остаётся на GPU. Об этом появится уведомление под кнопкой загрузки.'
                  : 'Auto-fit is enabled during load: if the context does not fit in VRAM, the KV cache moves to RAM while the model stays on GPU, and a notice is shown.' }}
              </li>
              <li>
                {{ isRu
                  ? 'При нехватке памяти и в ОЗУ система постепенно уменьшит слои на GPU или окно контекста.'
                  : 'If RAM is also tight, GPU layers or context window are automatically reduced step by step.' }}
              </li>
              <li>
                {{ isRu
                  ? 'В настройках модели также можно вручную снизить пресет до 32k или уменьшить значение «Слои GPU».'
                  : 'You can also manually switch to the 32k preset or lower the GPU layers value.' }}
              </li>
            </ul>
          </div>
        </div>

        <!-- Подвал -->
        <div class="p-3 border-t border-borderLine/30 bg-crust/40 flex justify-end">
          <button
            @click="$emit('close')"
            class="px-4 py-1.5 text-xs font-bold bg-accent text-crust rounded-lg hover:opacity-90 active:scale-95 transition-all"
          >
            {{ isRu ? 'Понятно' : 'Got it' }}
          </button>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup>
import { computed } from 'vue';
import { BookOpen, X } from 'lucide-vue-next';
import { useLocaleStore } from '@/stores/localeStore.js';

defineEmits(['close']);
const localeStore = useLocaleStore();
const isRu = computed(() => localeStore.currentLang === 'ru');
</script>
