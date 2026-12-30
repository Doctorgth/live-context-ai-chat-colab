import { describe, it, expect } from 'vitest';
import { estimateTokens, estimateWorkspaceContext } from '@/utils/tokens.js';

describe('tokens utils', () => {
  it('estimateTokens calculates english and cyrillic correctly', () => {
    expect(estimateTokens('')).toBe(0);
    expect(estimateTokens('Hello')).toBeGreaterThan(0);

    const eng = estimateTokens('Hello world');
    const ru = estimateTokens('Привет мир');
    expect(ru).toBeGreaterThan(0);
    expect(eng).toBeGreaterThan(0);
  });

  it('estimateWorkspaceContext calculates combined context weight', () => {
    const workspace = {
      system_prompt: 'System Prompt',
      always_append_message: 'Suffix',
      context_depth: 5,
      chat_history: [
        { id: 1, content: 'Pinned message', is_important: true, images: [] },
        { id: 2, content: 'Regular message', is_important: false, images: [] }
      ],
      attached_images: ['img1.png']
    };

    const tokens = estimateWorkspaceContext(workspace, 'Current user question');
    expect(tokens).toBeGreaterThan(258); // Включает токены за картинку (258) + текст
  });
});