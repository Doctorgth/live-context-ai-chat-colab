// frontend/src/stores/uiStore.js
import { defineStore } from 'pinia';
import { ref } from 'vue';

export const useUiStore = defineStore('ui', () => {
  const leftSidebarCollapsed = ref(false);
  const rightSidebarCollapsed = ref(false);

  const toggleLeftSidebar = () => {
    leftSidebarCollapsed.value = !leftSidebarCollapsed.value;
  };

  const toggleRightSidebar = () => {
    rightSidebarCollapsed.value = !rightSidebarCollapsed.value;
  };

  return {
    leftSidebarCollapsed,
    rightSidebarCollapsed,
    toggleLeftSidebar,
    toggleRightSidebar
  };
});