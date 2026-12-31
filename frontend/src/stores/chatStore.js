import { defineStore } from 'pinia';
import { ref } from 'vue';
import apiClient from '@/api/client.js';
import { useWorkspaceStore } from '@/stores/workspaceStore.js';
import { useLogStore } from '@/stores/logStore.js';

export const useChatStore = defineStore('chat', () => {
  const logStore = useLogStore();

  const chat_history = ref([]);
  const isStreaming = ref(false);
  const streamError = ref(null);
  const isLoadingHistory = ref(false);
  const hasMore = ref(true);
  let abortController = null;

  async function loadMessages(workspaceId, isInitial = false) {
    if (isLoadingHistory.value || (!hasMore.value && !isInitial)) return;

    isLoadingHistory.value = true;
    const beforeId = isInitial ? null : (chat_history.value.length > 0 ? chat_history.value[0].id : null);

    try {
      const response = await apiClient.get(`/workspaces/${workspaceId}/messages`, {
        params: { before_id: beforeId, limit: 50 }
      });

      const workspaceStore = useWorkspaceStore();
      // Игнорируем устаревший ответ, если пользователь уже переключил диалог
      if (workspaceStore.currentWorkspaceId && workspaceStore.currentWorkspaceId !== workspaceId) {
        return;
      }

      const newMsgs = Array.isArray(response.data) ? response.data : [];
      if (newMsgs.length < 50) {
        hasMore.value = false;
      }

      if (isInitial) {
        chat_history.value = newMsgs;
      } else {
        const existingIds = new Set(chat_history.value.map((m) => m.id));
        const uniqueOlder = newMsgs.filter((m) => !existingIds.has(m.id));
        chat_history.value = [...uniqueOlder, ...chat_history.value];
      }
    } catch (err) {
      logStore.addError(`[Pagination] Ошибка загрузки истории: ${err.message}`);
    } finally {
      isLoadingHistory.value = false;
    }
  }

  function setHistory(chatHistory) {
    chat_history.value = Array.isArray(chatHistory) ? chatHistory : [];
    hasMore.value = true;
    streamError.value = null;
  }

  async function sendMessage(workspaceId, userText, attachedImages = [], attachedFiles = []) {
    if (isStreaming.value) return;

    isStreaming.value = true;
    streamError.value = null;
    abortController = new AbortController();

    const workspaceStore = useWorkspaceStore();
    const tempUserId = Date.now();
    const tempAssistantId = tempUserId + 1;

    chat_history.value.push({
      id: tempUserId,
      role: 'user',
      content: userText,
      is_important: false,
      images: [...attachedImages],
      files: [...attachedFiles],
      fs_events: []
    });

    chat_history.value.push({
      id: tempAssistantId,
      role: 'assistant',
      content: '',
      is_important: false,
      images: [],
      files: [],
      fs_events: []
    });

    let currentUserMsgId = tempUserId;
    let currentAssistantMsgId = tempAssistantId;

    try {
      const response = await fetch('/api/chat/stream', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          workspace_id: workspaceId,
          message: userText,
          images: attachedImages,
          files: attachedFiles
        }),
        signal: abortController.signal
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || `Сбой сервера: ${response.status}`);
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder('utf-8');
      let buffer = '';
      let currentEvent = null;

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop();

        for (const line of lines) {
          const cleanLine = line.trim();
          if (!cleanLine) {
            currentEvent = null;
            continue;
          }

          if (cleanLine.startsWith('event:')) {
            currentEvent = cleanLine.replace('event:', '').trim();
          } else if (cleanLine.startsWith('data:') && currentEvent) {
            const dataStr = cleanLine.replace('data:', '').trim();
            let errorToThrow = null;

            try {
              const parsedData = JSON.parse(dataStr);

              if (currentEvent === 'chunk') {
                const idx = chat_history.value.findIndex(m => m.id === currentAssistantMsgId);
                if (idx !== -1) {
                  chat_history.value[idx].content += parsedData.chunk;
                }
              } else if (currentEvent === 'fs_events') {
                // Обновляем реальные ID сообщений из JSON
                const uIdx = chat_history.value.findIndex(m => m.id === currentUserMsgId);
                if (uIdx !== -1 && parsedData.user_message_id) {
                  chat_history.value[uIdx].id = parsedData.user_message_id;
                  currentUserMsgId = parsedData.user_message_id;
                }
                const aIdx = chat_history.value.findIndex(m => m.id === currentAssistantMsgId);
                if (aIdx !== -1) {
                  if (parsedData.assistant_message_id) {
                    chat_history.value[aIdx].id = parsedData.assistant_message_id;
                    currentAssistantMsgId = parsedData.assistant_message_id;
                  }
                  chat_history.value[aIdx].fs_events = parsedData.events || [];
                }

                // Синхронизируем память и цель в workspaceStore
                workspaceStore.applyFsMemoryState({
                  global_goal: parsedData.global_goal,
                  memory: parsedData.memory,
                  next_memory_id: parsedData.next_memory_id
                });

                // Удаляем из локальной ленты сообщения, удаленные ИИ через <fs_delete_message>
                const deletedIds = parsedData.deleted_message_ids || [];
                if (deletedIds.length > 0) {
                  const delSet = new Set(deletedIds.map(Number));
                  chat_history.value = chat_history.value.filter(m => !delSet.has(Number(m.id)));
                }

                // Подтягиваем актуальные FS-логи с бэкенда
                if ((parsedData.events || []).length > 0) {
                  logStore.fetchLogs();
                }
              } else if (currentEvent === 'error') {
                errorToThrow = new Error(parsedData.detail || 'Внутренняя ошибка модели.');
              }
            } catch (jsonErr) {
              console.error('Ошибка парсинга SSE JSON:', jsonErr);
            }

            currentEvent = null;
            if (errorToThrow) {
              throw errorToThrow;
            }
          }
        }
      }
    } catch (err) {
      if (err.name === 'AbortError') {
        return;
      }

      const errMsg = err.message || 'Непредвиденная ошибка';
      streamError.value = errMsg;
      logStore.addError(`[LLM] ${errMsg}`);
      await logStore.fetchLogs();

      const errIndex = chat_history.value.findIndex(m => m.id === currentAssistantMsgId);
      if (errIndex !== -1) {
        const currentContent = chat_history.value[errIndex].content;
        const separator = currentContent ? '\n\n---\n' : '';
        chat_history.value[errIndex].content = currentContent + `${separator}⚠️ **Ошибка генерации:** ${errMsg}`;
      }
    } finally {
      isStreaming.value = false;
      abortController = null;
      await workspaceStore.loadWorkspaceDetails(workspaceId);
    }
  }

  async function stopGeneration(workspaceId) {
    if (abortController) {
      abortController.abort();
      abortController = null;
    }
    isStreaming.value = false;
    if (workspaceId) {
      try {
        await apiClient.post(`/chat/abort/${workspaceId}`);
      } catch (err) {
        console.warn('[Abort] Не удалось отправить сигнал отмены:', err);
      }
    }
  }

  async function toggleMessagePin(workspaceId, message) {
    const originalStatus = message.is_important;
    const newStatus = !originalStatus;
    message.is_important = newStatus;

    try {
      await apiClient.put(`/workspaces/${workspaceId}/messages/${message.id}`, {
        is_important: newStatus
      });
    } catch (err) {
      message.is_important = originalStatus;
      logStore.addError(`[Pin] ${err.response?.data?.detail || err.message}`);
    }
  }

  async function deleteMessage(workspaceId, messageId) {
    const backupHistory = [...chat_history.value];
    chat_history.value = chat_history.value.filter(m => m.id !== messageId);

    try {
      await apiClient.delete(`/workspaces/${workspaceId}/messages/${messageId}`);
    } catch (err) {
      chat_history.value = backupHistory;
      logStore.addError(`[Delete] ${err.response?.data?.detail || err.message}`);
    }
  }

  async function editMessage(workspaceId, messageId, newContent) {
    const msgIndex = chat_history.value.findIndex(m => m.id === messageId);
    if (msgIndex === -1) return;

    const originalContent = chat_history.value[msgIndex].content;
    chat_history.value[msgIndex].content = newContent;

    try {
      await apiClient.put(`/workspaces/${workspaceId}/messages/${messageId}`, {
        content: newContent
      });
    } catch (err) {
      chat_history.value[msgIndex].content = originalContent;
      logStore.addError(`[Edit Message] ${err.response?.data?.detail || err.message}`);
    }
  }

  async function regenerateMessage(workspaceId) {
    if (isStreaming.value || chat_history.value.length === 0 || !workspaceId) return;

    const safeDeleteRemote = async (msgId) => {
      if (msgId === undefined || msgId === null) return;
      try {
        await apiClient.delete(`/workspaces/${workspaceId}/messages/${msgId}`);
      } catch (err) {
        // Если сообщение уже удалено или ID был временным — не прерываем регенерацию
        if (err.response?.status !== 404) {
          throw err;
        }
      }
    };

    const lastMsg = chat_history.value[chat_history.value.length - 1];
    let userText = '';
    let userImages = [];
    let userFiles = [];

    try {
      if (lastMsg.role === 'assistant') {
        // Ищем ближайшее предыдущее сообщение пользователя (на случай, если FS-Optimize удалил соседнее)
        let userIdx = -1;
        for (let i = chat_history.value.length - 2; i >= 0; i--) {
          if (chat_history.value[i].role === 'user') {
            userIdx = i;
            break;
          }
        }
        if (userIdx === -1) {
          logStore.addError('[Regenerate] Не найдено предыдущее сообщение пользователя для повторной генерации.');
          return;
        }

        const prevUserMsg = chat_history.value[userIdx];
        userText = prevUserMsg.content;
        userImages = [...(prevUserMsg.images || [])];
        userFiles = [...(prevUserMsg.files || [])];

        await safeDeleteRemote(lastMsg.id);
        chat_history.value.pop();

        // Удаляем также исходное сообщение пользователя, если оно шло непосредственно перед ответом ИИ
        if (userIdx === chat_history.value.length - 1) {
          await safeDeleteRemote(prevUserMsg.id);
          chat_history.value.pop();
        }
      } else if (lastMsg.role === 'user') {
        userText = lastMsg.content;
        userImages = [...(lastMsg.images || [])];
        userFiles = [...(lastMsg.files || [])];

        await safeDeleteRemote(lastMsg.id);
        chat_history.value.pop();
      } else {
        return;
      }

      await sendMessage(workspaceId, userText, userImages, userFiles);
    } catch (err) {
      logStore.addError(`[Regenerate] ${err.response?.data?.detail || err.message}`);
    }
  }

  async function executeMessageFsTags(workspaceId, messageId) {
    const workspaceStore = useWorkspaceStore();
    try {
      const response = await apiClient.post(`/workspaces/${workspaceId}/messages/${messageId}/execute-fs`);
      const data = response.data;

      const target = chat_history.value.find(m => Number(m.id) === Number(messageId));
      if (target) {
        target.fs_events = data.events || [];
      }

      workspaceStore.applyFsMemoryState({
        global_goal: data.global_goal,
        memory: data.memory,
        next_memory_id: data.next_memory_id
      });

      const deletedIds = data.deleted_message_ids || [];
      if (deletedIds.length > 0) {
        const delSet = new Set(deletedIds.map(Number));
        chat_history.value = chat_history.value.filter(m => !delSet.has(Number(m.id)));
      }

      await logStore.fetchLogs();
      await workspaceStore.loadWorkspaceDetails(workspaceId);
      return data;
    } catch (err) {
      const errMsg = err.response?.data?.detail || err.message;
      logStore.addError(`[FS-Manual] Ошибка выполнения тегов: ${errMsg}`);
      throw err;
    }
  }

  async function jumpToMessage(workspaceId, messageId) {
    isLoadingHistory.value = true;
    chat_history.value = [];
    hasMore.value = true;

    try {
      const response = await apiClient.get(`/workspaces/${workspaceId}/messages`, {
        params: { around_id: messageId, limit: 50 }
      });
      chat_history.value = response.data;
    } catch (err) {
      logStore.addError(`[Search Jump] Ошибка: ${err.message}`);
    } finally {
      isLoadingHistory.value = false;
    }
  }

  return {
    chat_history,
    isStreaming,
    streamError,
    isLoadingHistory,
    jumpToMessage,
    hasMore,
    loadMessages,
    setHistory,
    sendMessage,
    stopGeneration,
    toggleMessagePin,
    deleteMessage,
    editMessage,
    regenerateMessage,
    executeMessageFsTags
  };
});