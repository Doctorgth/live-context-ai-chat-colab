import { describe, it, expect } from 'vitest';
import {
  hasFsControlTags,
  parseThinkingContent,
  renderMarkdown,
  stripFsControlTags,
  stripMarkdownToText
} from '@/utils/markdown.js';

describe('markdown util', () => {
  it('returns empty string for empty input', () => {
    expect(renderMarkdown('')).toBe('');
    expect(renderMarkdown(null)).toBe('');
  });

  it('renders html from markdown text', () => {
    const html = renderMarkdown('**bold text**');
    expect(html).toContain('<strong>bold text</strong>');
  });

  it('renders code block with copy button and without execute-xml-button', () => {
    const codeMd = '```js\nconsole.log("hello");\n```';
    const html = renderMarkdown(codeMd);

    expect(html).toContain('code-block-wrapper');
    expect(html).toContain('copy-button');
    expect(html).not.toContain('execute-xml-button');
    expect(html).toContain('console.log');
  });

  it('strips markdown to plain text for Copy as text', () => {
    const md = '### Заголовок\n**Жирный** и `код` и [ссылка](https://example.com)';
    const plain = stripMarkdownToText(md);
    expect(plain).toContain('Заголовок');
    expect(plain).toContain('Жирный');
    expect(plain).toContain('код');
    expect(plain).toContain('ссылка');
    expect(plain).not.toContain('**');
    expect(plain).not.toContain('###');
  });

  it('strips only FS control tags and preserves other tags', () => {
    const raw =
      'Ответ пользователю.\n' +
      '<fs_goal>Обновить ТЗ</fs_goal>\n' +
      '<fs_memory action="add">Секрет памяти</fs_memory>\n' +
      '<fs_delete_message id=3 />\n' +
      '<custom_tag>Сохранить</custom_tag>';
    expect(hasFsControlTags(raw)).toBe(true);
    const cleaned = stripFsControlTags(raw);
    expect(cleaned).toContain('Ответ пользователю.');
    expect(cleaned).not.toContain('Обновить ТЗ');
    expect(cleaned).not.toContain('Секрет памяти');
    expect(cleaned).not.toContain('fs_delete_message');
    expect(cleaned).toContain('<custom_tag>Сохранить</custom_tag>');
  });

  it('strips incomplete trailing FS tag during streaming when requested', () => {
    const raw = 'Текст ответа\n<fs_memory action="add">ещё печатается';
    expect(stripFsControlTags(raw, { stripIncomplete: true })).toBe('Текст ответа');
  });

  it('parses thinking content both with full pair and closing-only </think>', () => {
    const pair = parseThinkingContent('<think>\nРассуждаю\n</think>\n\nФинальный ответ');
    expect(pair.thinking).toBe('Рассуждаю');
    expect(pair.answer).toBe('Финальный ответ');
    expect(pair.isThinkingInProgress).toBe(false);

    const closeOnly = parseThinkingContent('This is a casual greeting.\n</think>\n\nЗдарова! Готов к делу.');
    expect(closeOnly.thinking).toBe('This is a casual greeting.');
    expect(closeOnly.answer).toBe('Здарова! Готов к делу.');
    expect(closeOnly.isThinkingInProgress).toBe(false);

    const streaming = parseThinkingContent('<think>\nЕщё думаю...');
    expect(streaming.thinking).toBe('Ещё думаю...');
    expect(streaming.answer).toBe('');
    expect(streaming.isThinkingInProgress).toBe(true);
  });
});