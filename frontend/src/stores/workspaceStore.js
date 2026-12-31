import { defineStore } from 'pinia';
import { ref, shallowRef, computed, watch } from 'vue';
import * as workspaceApi from '@/api/workspaces.js';
import * as driveApi from '@/api/drive.js';
import * as modelApi from '@/api/models.js';
import * as configApi from '@/api/config.js';
import { useLogStore } from '@/stores/logStore.js';
import { fetchTokenCount } from '@/api/tokens.js';

async function getChatStore() {
  const { useChatStore } = await import('@/stores/chatStore.js');
  return useChatStore();
}

export const useWorkspaceStore = defineStore('workspace', () => {
  const logStore = useLogStore();

  const workspaces = shallowRef([]);
  const currentWorkspaceId = ref(localStorage.getItem('last_active_workspace_id'));
  const currentWorkspaceData = shallowRef(null);
  const isLoading = ref(false);
  const isWaitingForServer = ref(false);
  const error = ref(null);

  const tokenInfo = ref({ total: 0, parts: {} });
  const isCountingTokens = ref(false);
  const targetMessageId = ref(null);

  const showRenameModal = ref(false);
  const renameTarget = ref(null);
  const showDeleteModal = ref(false);
  const deleteTarget = ref(null);

  // Состояние Google Диска, Модели и глобальных FS-промптов
  const driveStatus = ref({
    connected: false,
    drive_root: '/content/drive/MyDrive',
    active_storage_path: '',
    dialogs_dir: '',
    in_colab: false,
  });

  const modelStatus = ref({
    model_mode: 'hf_url',
    hf_model_url: '',
    disk_model_path: '',
    n_ctx: 131072,
    n_gpu_layers: -1,
    flash_attn: true,
    cache_type: 'q8_0',
    mock_mode: false,
    loaded: false,
    loaded_model_path: null,
    loaded_model_name: null,
    is_loading: false,
    load_error: null,
    fallback_info: {
      applied: false,
      message: '',
      kqv_in_ram: false,
      effective_layers: -1,
      effective_n_ctx: 131072,
    },
    llama_cpp_installed: false,
    download: {
      status: 'idle',
      url: '',
      filename: '',
      target_path: '',
      downloaded_bytes: 0,
      total_bytes: 0,
      percent: 0,
      speed_mb_s: 0,
      error: null,
    },
    vm_models: [],
  });

  const promptsConfig = ref({
    default_system_prompt: '',
    memory_system_prompt: '',
    optimize_system_prompt: '',
  });

  const systemPromptPresets = ref([]);

  const currentWorkspace = computed(() => currentWorkspaceData.value);

  function openRenameModal(ws) {
    renameTarget.value = ws;
    showRenameModal.value = true;
  }

  function openDeleteModal(ws) {
    deleteTarget.value = ws;
    showDeleteModal.value = true;
  }

  async function updateTokenCount(text = '', images = []) {
    if (!currentWorkspaceId.value) return;
    isCountingTokens.value = true;
    try {
      const data = await fetchTokenCount(currentWorkspaceId.value, text, images);
      tokenInfo.value = { total: data.total_tokens, parts: data.parts };
    } catch (err) {
      console.error('[Tokens] Ошибка подсчета:', err);
    } finally {
      isCountingTokens.value = false;
    }
  }

  async function loadWorkspaceDetails(id) {
    try {
      const data = await workspaceApi.getWorkspace(id);
      currentWorkspaceData.value = data;
    } catch (err) {
      console.error('[WorkspaceStore] Ошибка загрузки диалога:', err);
    }
  }

  async function fetchDriveStatus() {
    try {
      driveStatus.value = await driveApi.getDriveStatus();
    } catch (err) {
      console.error('[Drive] Ошибка статуса:', err);
    }
  }

  async function fetchModelStatus() {
    try {
      modelStatus.value = await modelApi.getModelStatus();
    } catch (err) {
      console.error('[Model] Ошибка статуса:', err);
    }
  }

  async function fetchPromptsConfig() {
    try {
      promptsConfig.value = await configApi.getPromptsConfig();
    } catch (err) {
      console.error('[Config] Ошибка загрузки промптов:', err);
    }
  }

  async function fetchSystemPromptPresets() {
    try {
      const data = await configApi.getSystemPromptPresets();
      systemPromptPresets.value = data.presets || [];
    } catch (err) {
      console.error('[Config] Ошибка загрузки пресетов системных промптов:', err);
    }
  }

  async function connectGoogleDrive(driveRoot = null, migrateLocal = false) {
    const res = await driveApi.connectDrive(driveRoot, migrateLocal);
    await fetchDriveStatus();
    await fetchModelStatus();
    await fetchPromptsConfig();
    await fetchSystemPromptPresets();
    await fetchWorkspaces();
    await logStore.fetchLogs();
    return res;
  }

  async function disconnectGoogleDrive() {
    await driveApi.disconnectDrive();
    await fetchDriveStatus();
    await fetchModelStatus();
    await fetchPromptsConfig();
    await fetchSystemPromptPresets();
    await fetchWorkspaces();
    await logStore.fetchLogs();
  }

  function applyFsMemoryState({ global_goal, memory, next_memory_id }) {
    if (!currentWorkspaceData.value) return;
    currentWorkspaceData.value = {
      ...currentWorkspaceData.value,
      global_goal: global_goal !== undefined ? global_goal : currentWorkspaceData.value.global_goal,
      memory: memory !== undefined ? memory : currentWorkspaceData.value.memory,
      next_memory_id: next_memory_id !== undefined ? next_memory_id : currentWorkspaceData.value.next_memory_id,
    };
  }

  async function fetchWorkspaces() {
    isLoading.value = true;
    error.value = null;
    try {
      const data = await workspaceApi.getWorkspaces();
      workspaces.value = data;
      isWaitingForServer.value = false;

      if (workspaces.value.length > 0) {
        if (!currentWorkspaceId.value || !workspaces.value.some((w) => w.id === currentWorkspaceId.value)) {
          currentWorkspaceId.value = workspaces.value[0].id;
        }
        await loadWorkspaceDetails(currentWorkspaceId.value);
        const chatStore = await getChatStore();
        await chatStore.loadMessages(currentWorkspaceId.value, true);
      } else {
        currentWorkspaceId.value = null;
        currentWorkspaceData.value = null;
        const chatStore = await getChatStore();
        chatStore.setHistory([]);
      }
      return true;
    } catch (err) {
      const isTransient = !err.response || err.response.status >= 500;
      if (isTransient) {
        isWaitingForServer.value = true;
        await new Promise((resolve) => setTimeout(resolve, 2000));
        return fetchWorkspaces();
      }
      const errMsg = err.response?.data?.detail || 'Не удалось загрузить диалоги с сервера';
      error.value = errMsg;
      logStore.addError(`[HTTP][Workspaces] ${errMsg}`);
      return false;
    } finally {
      isLoading.value = false;
    }
  }

  async function selectWorkspace(id) {
    if (workspaces.value.some((w) => w.id === id)) {
      if (currentWorkspaceId.value !== id) {
        const chatStore = await getChatStore();
        chatStore.setHistory([]);
        currentWorkspaceId.value = id;
        await loadWorkspaceDetails(id);
        await chatStore.loadMessages(id, true);
      }
    }
  }

  async function createNewWorkspace(name) {
    isLoading.value = true;
    try {
      const newWs = await workspaceApi.createWorkspace({ name });
      workspaces.value = [
        ...workspaces.value,
        {
          id: newWs.id,
          name: newWs.name,
          memory_enabled: Boolean(newWs.memory_enabled),
          optimize_enabled: Boolean(newWs.optimize_enabled),
          messages_count: 0,
          memory_count: 0,
        },
      ];
      currentWorkspaceId.value = newWs.id;
      currentWorkspaceData.value = newWs;
      const chatStore = await getChatStore();
      chatStore.setHistory([]);
    } catch (err) {
      const errMsg = err.response?.data?.detail || 'Не удалось создать диалог';
      logStore.addError(`[HTTP][Create] ${errMsg}`);
      throw err;
    } finally {
      isLoading.value = false;
    }
  }

  async function cloneWorkspace(baseId, name) {
    isLoading.value = true;
    try {
      const clonedWs = await workspaceApi.createWorkspace({
        name: `${name} (Копия)`,
        base_workspace_id: baseId,
      });
      workspaces.value = [
        ...workspaces.value,
        {
          id: clonedWs.id,
          name: clonedWs.name,
          memory_enabled: Boolean(clonedWs.memory_enabled),
          optimize_enabled: Boolean(clonedWs.optimize_enabled),
          messages_count: 0,
          memory_count: clonedWs.memory?.length || 0,
        },
      ];
      currentWorkspaceId.value = clonedWs.id;
      currentWorkspaceData.value = clonedWs;
      const chatStore = await getChatStore();
      await chatStore.loadMessages(clonedWs.id, true);
    } catch (err) {
      const errMsg = err.response?.data?.detail || 'Не удалось клонировать диалог';
      logStore.addError(`[HTTP][Clone] ${errMsg}`);
      throw err;
    } finally {
      isLoading.value = false;
    }
  }

  async function updateWorkspaceSettings(id, payload) {
    try {
      const updatedWs = await workspaceApi.updateWorkspace(id, payload);
      const index = workspaces.value.findIndex((w) => w.id === id);
      if (index !== -1) {
        const newList = [...workspaces.value];
        newList[index] = {
          ...newList[index],
          id: updatedWs.id,
          name: updatedWs.name,
          memory_enabled: Boolean(updatedWs.memory_enabled),
          optimize_enabled: Boolean(updatedWs.optimize_enabled),
        };
        workspaces.value = newList;
      }
      if (currentWorkspaceId.value === id) {
        currentWorkspaceData.value = updatedWs;
      }
    } catch (err) {
      const errMsg = err.response?.data?.detail || 'Не удалось сохранить настройки диалога';
      logStore.addError(`[HTTP][Update] ${errMsg}`);
      throw err;
    }
  }

  async function deleteWorkspace(id) {
    try {
      await workspaceApi.deleteWorkspace(id);
      workspaces.value = workspaces.value.filter((w) => w.id !== id);
      if (currentWorkspaceId.value === id) {
        if (workspaces.value.length > 0) {
          currentWorkspaceId.value = workspaces.value[0].id;
          await loadWorkspaceDetails(currentWorkspaceId.value);
          const chatStore = await getChatStore();
          await chatStore.loadMessages(currentWorkspaceId.value, true);
        } else {
          currentWorkspaceId.value = null;
          currentWorkspaceData.value = null;
          const chatStore = await getChatStore();
          chatStore.setHistory([]);
        }
      }
    } catch (err) {
      const errMsg = err.response?.data?.detail || 'Не удалось удалить диалог';
      logStore.addError(`[HTTP][Delete] ${errMsg}`);
      throw err;
    }
  }

  watch(currentWorkspaceId, (newId) => {
    if (newId) {
      localStorage.setItem('last_active_workspace_id', newId);
    } else {
      localStorage.removeItem('last_active_workspace_id');
    }
  });

  return {
    workspaces,
    currentWorkspaceId,
    isLoading,
    error,
    currentWorkspace,
    tokenInfo,
    isCountingTokens,
    isWaitingForServer,
    targetMessageId,
    driveStatus,
    modelStatus,
    promptsConfig,
    systemPromptPresets,
    updateTokenCount,
    showRenameModal,
    renameTarget,
    showDeleteModal,
    deleteTarget,
    openRenameModal,
    openDeleteModal,
    fetchWorkspaces,
    fetchDriveStatus,
    fetchModelStatus,
    fetchPromptsConfig,
    fetchSystemPromptPresets,
    connectGoogleDrive,
    disconnectGoogleDrive,
    applyFsMemoryState,
    loadWorkspaceDetails,
    selectWorkspace,
    createNewWorkspace,
    cloneWorkspace,
    updateWorkspaceSettings,
    deleteWorkspace,
  };
});