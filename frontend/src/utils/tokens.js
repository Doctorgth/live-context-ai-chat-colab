export function estimateTokens(text) {
  if (!text) return 0;
  const cyrillicRegex = /[а-яёА-ЯЁ]/g;
  const cyrillicCount = (text.match(cyrillicRegex) || []).length;
  const otherCount = text.length - cyrillicCount;
  return Math.ceil(cyrillicCount / 1.5 + otherCount / 3.8);
}

export function estimateWorkspaceContext(workspace, currentInput = '') {
  if (!workspace) return 0;
  let totalTokens = 0;

  totalTokens += estimateTokens(workspace.system_prompt || '');
  totalTokens += estimateTokens(workspace.always_append_message || '');
  totalTokens += estimateTokens(currentInput);

  if (workspace.memory_enabled) {
    totalTokens += estimateTokens(workspace.global_goal || '');
    for (const m of workspace.memory || []) {
      totalTokens += estimateTokens(m.content || '');
    }
  }

  const chat_history = workspace.chat_history || [];
  const depth = workspace.context_depth !== undefined ? workspace.context_depth : 10;

  const pinned = chat_history.filter((m) => m.is_important);
  const unpinned = chat_history.filter((m) => !m.is_important);
  const recentUnpinned = depth >= 100 ? unpinned : depth > 0 ? unpinned.slice(-depth) : [];

  const seenIds = new Set();
  for (const msg of [...pinned, ...recentUnpinned]) {
    if (!seenIds.has(msg.id)) {
      seenIds.add(msg.id);
      totalTokens += estimateTokens(msg.content || '');
      totalTokens += (msg.images?.length || 0) * 258;
    }
  }

  if (workspace.attached_images) {
    totalTokens += workspace.attached_images.length * 258;
  }

  return totalTokens;
}