import { describe, it, expect, beforeEach, vi } from 'vitest';
import { setActivePinia, createPinia } from 'pinia';
import { useChatStore } from '@/stores/chatStore.js';

vi.mock('@/api/client.js', () => ({
  default: {
    get: vi.fn().mockResolvedValue({ data: [] }),
    put: vi.fn().mockResolvedValue({ data: { id: 1, is_important: true } }),
    delete: vi.fn().mockResolvedValue({ data: {} }),
    post: vi.fn().mockResolvedValue({ data: {} })
  }
}));

describe('chatStore', () => {
  beforeEach(() => {
    setActivePinia(createPinia());
  });

  it('sets and clears history', () => {
    const store = useChatStore();
    store.chat_history = [{ id: 1, content: 'test' }];
    expect(store.chat_history.length).toBe(1);

    store.setHistory([]);
    expect(store.chat_history.length).toBe(0);
    expect(store.hasMore).toBe(true);
  });

  it('optimistically updates message pin status', async () => {
    const store = useChatStore();
    const msg = { id: 1, is_important: false, content: 'Test msg' };
    store.chat_history = [msg];

    await store.toggleMessagePin('ws-1', msg);
    expect(msg.is_important).toBe(true);
  });
});