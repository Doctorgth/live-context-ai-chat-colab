import MarkdownIt from 'markdown-it';
import hljs from 'highlight.js';

const md = new MarkdownIt({
  html: false,
  xhtmlOut: false,
  breaks: true,
  langPrefix: 'language-',
  linkify: true,
  typographer: true,
  highlight: function (str, lang) {
    let highlightedContent = '';
    const langClass = lang ? `language-${lang}` : '';

    if (lang && hljs.getLanguage(lang)) {
      try {
        highlightedContent = hljs.highlight(str, { language: lang, ignoreIllegals: true }).value;
      } catch (e) {
        highlightedContent = md.utils.escapeHtml(str);
      }
    } else {
      highlightedContent = md.utils.escapeHtml(str);
    }

    const safeCode = encodeURIComponent(str.trim());

    return `
      <div class="code-block-wrapper relative group">
        <pre class="hljs ${langClass}"><code>${highlightedContent}</code></pre>
        <div class="absolute bottom-2 right-2 flex gap-2 z-10 opacity-0 group-hover:opacity-100 transition-opacity">
          <button class="copy-button relative flex items-center gap-1 px-2 py-1 bg-[rgb(var(--color-surface)/0.8)] border border-[rgb(var(--color-border)/0.5)] rounded text-[rgb(var(--color-subtext))] hover:bg-[rgb(var(--color-mantle))] hover:text-accent transition-colors" data-code="${safeCode}" style="bottom: auto; right: auto; width: auto; opacity: 1;">
            <svg class="copy-icon w-3.5 h-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path></svg>
            <span class="text-[10px] font-bold">Copy</span>
          </button>
        </div>
      </div>
    `.trim();
  }
});

const FS_GOAL_RE = /<\s*fs_goal(?:\s+[^>]*)?\s*>[\s\S]*?<\s*\/\s*fs_goal\s*>/gi;
const FS_MEMORY_PAIR_RE = /<\s*fs_memory(?:\s+[^>]*)?\s*>[\s\S]*?<\s*\/\s*fs_memory\s*>/gi;
const FS_MEMORY_SELF_RE = /<\s*fs_memory(?:\s+[^>]*)?\s*\/\s*>/gi;
const FS_DELETE_MSG_RE = /<\s*fs_delete_message(?:\s+[^>]*)?\s*(?:\/>|>\s*(?:<\s*\/\s*fs_delete_message\s*>)?)/gi;
const FS_INCOMPLETE_RE = /<\s*(?:fs_goal|fs_memory|fs_delete_message)(?:\s[\s\S]*)?$/i;

/**
 * Вырезает ТОЛЬКО управляющие FS-теги (<fs_goal>, <fs_memory>, <fs_delete_message>)
 * для скрытия их содержимого в чате при включенной автоматической интерпретации.
 * Другие XML/HTML теги не затрагиваются.
 */
export function stripFsControlTags(raw, { stripIncomplete = false } = {}) {
  if (!raw) return '';
  let out = raw
    .replace(FS_GOAL_RE, '')
    .replace(FS_MEMORY_PAIR_RE, '')
    .replace(FS_MEMORY_SELF_RE, '')
    .replace(FS_DELETE_MSG_RE, '');
  if (stripIncomplete) {
    out = out.replace(FS_INCOMPLETE_RE, '');
  }
  return out
    .replace(/[ \t]+\n/g, '\n')
    .replace(/\n{3,}/g, '\n\n')
    .trim();
}

export function hasFsControlTags(raw) {
  if (!raw) return false;
  return (
    /<\s*fs_goal(?:\s|>)/i.test(raw) ||
    /<\s*fs_memory(?:\s|>|\/)/i.test(raw) ||
    /<\s*fs_delete_message(?:\s|>|\/)/i.test(raw)
  );
}

export function renderMarkdown(content) {
  if (!content) return '';
  return md.render(content);
}

/**
 * Преобразует Markdown-текст в чистый текст (для функции "Copy as text").
 */
export function stripMarkdownToText(raw) {
  if (!raw) return '';
  const html = md.render(raw);
  if (typeof document !== 'undefined') {
    const tmp = document.createElement('div');
    tmp.innerHTML = html;
    // Убираем кнопки копирования из HTML-блоков кода
    tmp.querySelectorAll('.copy-button').forEach((el) => el.remove());
    return (tmp.textContent || tmp.innerText || '').replace(/\n{3,}/g, '\n\n').trim();
  }
  return raw
    .replace(/```[\s\S]*?\n([\s\S]*?)```/g, '$1')
    .replace(/`([^`]+)`/g, '$1')
    .replace(/!\[([^\]]*)\]\([^)]+\)/g, '$1')
    .replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')
    .replace(/^#{1,6}\s+/gm, '')
    .replace(/(\*\*|__)(.*?)\1/g, '$2')
    .replace(/(\*|_)(.*?)\1/g, '$2')
    .replace(/^>\s?/gm, '')
    .trim();
}