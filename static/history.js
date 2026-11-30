const STORAGE_KEY = 'studyRoom.conversations.v1';
const list = document.querySelector('#history-list');
const emptyState = document.querySelector('#history-empty');
const countLabel = document.querySelector('#history-count');

function loadConversations() {
  try {
    const conversations = JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]');
    return Array.isArray(conversations) ? conversations.filter((item) => item && item.id && Array.isArray(item.messages)) : [];
  } catch {
    return [];
  }
}

function formatDate(value) {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return 'Saved conversation';
  return new Intl.DateTimeFormat(undefined, {
    month: 'short', day: 'numeric', year: 'numeric',
  }).format(date);
}

function renderHistory() {
  const conversations = loadConversations().sort((first, second) => (
    (second.updatedAt || '').localeCompare(first.updatedAt || '')
  ));
  const count = conversations.length;
  countLabel.textContent = `${count} ${count === 1 ? 'conversation' : 'conversations'}`;
  emptyState.hidden = count > 0;
  list.hidden = count === 0;
  list.replaceChildren();

  conversations.forEach((conversation) => {
    const entry = document.createElement('article');
    entry.className = 'history-entry';

    const openLink = document.createElement('a');
    openLink.className = 'history-open';
    openLink.href = `/chat?id=${encodeURIComponent(conversation.id)}`;

    const title = document.createElement('span');
    title.className = 'history-entry-title';
    title.textContent = conversation.title || 'Untitled conversation';

    const lastUserMessage = conversation.messages
      .slice()
      .reverse()
      .find((message) => message.role === 'user');
    const preview = document.createElement('span');
    preview.className = 'history-entry-preview';
    const previewText = lastUserMessage?.text || 'Open this conversation';
    preview.textContent = previewText.length > 110 ? `${previewText.slice(0, 107)}…` : previewText;
    openLink.append(title, preview);

    const date = document.createElement('time');
    date.className = 'history-entry-date';
    date.dateTime = conversation.updatedAt || '';
    date.textContent = formatDate(conversation.updatedAt);

    const deleteButton = document.createElement('button');
    deleteButton.className = 'delete-entry';
    deleteButton.type = 'button';
    deleteButton.textContent = 'Delete';
    deleteButton.setAttribute('aria-label', `Delete ${conversation.title || 'conversation'}`);
    deleteButton.addEventListener('click', () => {
      const remaining = loadConversations().filter((item) => item.id !== conversation.id);
      localStorage.setItem(STORAGE_KEY, JSON.stringify(remaining));
      renderHistory();
    });

    entry.append(openLink, date, deleteButton);
    list.append(entry);
  });
}

renderHistory();
