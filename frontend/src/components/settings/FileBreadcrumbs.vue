<!-- frontend/src/components/settings/FileBreadcrumbs.vue -->
<template>
  <div class="flex items-center gap-1 overflow-x-auto no-scrollbar py-1 text-[11px] font-mono">
    <button
      @click="$emit('navigate', '/') "
      class="p-1 hover:bg-surface rounded text-subtext hover:text-accent"
    >
      <Home class="w-3.5 h-3.5" />
    </button>

    <template v-for="(segment, index) in segments" :key="index">
      <ChevronRight class="w-3 h-3 text-subtext/30 flex-shrink-0" />
      <button
        @click="navigateTo(index)"
        class="px-1.5 py-0.5 hover:bg-surface rounded whitespace-nowrap transition-colors"
        :class="index === segments.length - 1 ? 'text-accent font-bold' : 'text-subtext'"
      >
        {{ segment }}
      </button>
    </template>
  </div>
</template>

<script setup>
import { computed } from 'vue';
import { Home, ChevronRight } from 'lucide-vue-next';

const props = defineProps({
  path: { type: String, required: true }
});

const emit = defineEmits(['navigate']);

const segments = computed(() => {
  return props.path.split(/[/\\]/).filter(s => s.length > 0);
});

const navigateTo = (index) => {
  const targetSegments = segments.value.slice(0, index + 1);
  // Определяем разделитель на основе исходного пути (win vs unix)
  const separator = props.path.includes('\\') ? '\\' : '/';
  const newPath = (props.path.startsWith('/') ? '/' : '') + targetSegments.join(separator);
  emit('navigate', newPath);
};
</script>