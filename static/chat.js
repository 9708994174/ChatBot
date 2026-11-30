const STORAGE_KEY = 'studyRoom.conversations.v1';
const form = document.querySelector('#chat-form');
const input = document.querySelector('#message-input');
const messagesElement = document.querySelector('#messages');
const sendButton = document.querySelector('#send-button');
const voiceButton = document.querySelector('#voice-button');
const voiceStatus = document.querySelector('#voice-status');
const historyToggle = document.querySelector('#history-toggle');
const historyPanel = document.querySelector('#history-panel');
const historyBackdrop = document.querySelector('#history-backdrop');
const historyClose = document.querySelector('#history-close');
const historyPanelList = document.querySelector('#history-panel-list');
const historyPanelEmpty = document.querySelector('#history-panel-empty');

const ALLOWED_TAGS = new Set([
  'a', 'blockquote', 'br', 'code', 'em', 'h2', 'h3', 'h4', 'hr', 'li',
  'ol', 'p', 'pre', 'strong', 'table', 'tbody', 'td', 'th', 'thead', 'tr', 'ul',
]);
const DROP_CONTENT_TAGS = new Set(['script', 'style', 'iframe', 'object', 'svg', 'math']);

function readConversations() {
  try {
    const stored = JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]');
    return Array.isArray(stored) ? stored.filter((item) => item && Array.isArray(item.messages)) : [];
  } catch {
    return [];
  }
}

function safeMarkup(markup) {
  const parsed = document.createElement('template');
  parsed.innerHTML = markup;
  const fragment = document.createDocumentFragment();

  function copyNodes(source, destination) {
    source.childNodes.forEach((node) => {
      if (node.nodeType === Node.TEXT_NODE) {
        destination.append(document.createTextNode(node.textContent || ''));
        return;
      }
      if (node.nodeType !== Node.ELEMENT_NODE) return;

      const tag = node.tagName.toLowerCase();
      if (DROP_CONTENT_TAGS.has(tag)) return;
      if (!ALLOWED_TAGS.has(tag)) {
        copyNodes(node, destination);
        return;
      }

      const cleanNode = document.createElement(tag);
      if (tag === 'a') {
        const href = node.getAttribute('href') || '';
        try {
          const parsedUrl = new URL(href, window.location.origin);
          if (['http:', 'https:', 'mailto:'].includes(parsedUrl.protocol)) {
            cleanNode.setAttribute('href', href);
          }
        } catch {
          // Ignore malformed links from locally stored history.
        }
        const title = node.getAttribute('title');
        if (title) cleanNode.setAttribute('title', title);
      }
      copyNodes(node, cleanNode);
      destination.append(cleanNode);
    });
  }

  copyNodes(parsed.content, fragment);
  return fragment;
}

function speakText(text, button) {
  if (!('speechSynthesis' in window) || !('SpeechSynthesisUtterance' in window)) {
    setVoiceStatus('Read-aloud is not supported in this browser.', true);
    return;
  }
  if (window.speechSynthesis.speaking) {
    window.speechSynthesis.cancel();
    if (button.getAttribute('aria-pressed') === 'true') {
      button.setAttribute('aria-pressed', 'false');
      button.querySelector('span').textContent = 'Listen';
      return;
    }
  }

  document.querySelectorAll('.listen-button[aria-pressed="true"]').forEach((activeButton) => {
    activeButton.setAttribute('aria-pressed', 'false');
    activeButton.querySelector('span').textContent = 'Listen';
  });
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.lang = document.documentElement.lang || navigator.language || 'en-US';
  utterance.onend = utterance.onerror = () => {
    button.setAttribute('aria-pressed', 'false');
    button.querySelector('span').textContent = 'Listen';
  };
  button.setAttribute('aria-pressed', 'true');
  button.querySelector('span').textContent = 'Stop';
  window.speechSynthesis.speak(utterance);
}

function addMessage(text, role, html = '') {
  const article = document.createElement('article');
  article.className = `chat-message ${role === 'user' ? 'user-chat-message' : 'assistant-message'}`;

  const label = document.createElement('p');
  label.className = 'message-label';
  label.textContent = role === 'user' ? 'YOU' : 'AEROBAY AERO EXPLORER · LEARNING GUIDE';

  const content = document.createElement('div');
  content.className = 'answer-content';
  if (role === 'assistant' && html) {
    content.append(safeMarkup(html));
  } else {
    content.textContent = text;
  }
  const plainText = content.textContent || text;

  if (role === 'assistant') {
    const header = document.createElement('div');
    header.className = 'message-actions';
    header.append(label);
    if ('speechSynthesis' in window && 'SpeechSynthesisUtterance' in window && text) {
      const listenButton = document.createElement('button');
      listenButton.type = 'button';
      listenButton.className = 'listen-button';
      listenButton.setAttribute('aria-label', 'Read this answer aloud');
      listenButton.setAttribute('aria-pressed', 'false');
      listenButton.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 10v4h4l5 4V6l-5 4H4z"></path><path d="M17 9a5 5 0 0 1 0 6m2.5-8.5a8.5 8.5 0 0 1 0 11"></path></svg><span>Listen</span>';
      listenButton.addEventListener('click', () => speakText(plainText, listenButton));
      header.append(listenButton);
    }
    article.append(header, content);
  } else {
    article.append(label, content);
  }

  messagesElement.append(article);
  messagesElement.scrollTop = messagesElement.scrollHeight;
  return article;
}

function showTyping() {
  const indicator = addMessage('', 'assistant');
  indicator.classList.add('typing');
  const content = indicator.querySelector('.answer-content');
  content.setAttribute('aria-label', 'Preparing an answer');
  for (let count = 0; count < 3; count += 1) {
    const dot = document.createElement('span');
    dot.className = 'typing-dot';
    content.append(dot);
  }
  return indicator;
}

function setVoiceStatus(message, isError = false) {
  voiceStatus.textContent = message;
  voiceStatus.classList.toggle('error', isError);
  voiceStatus.hidden = !message;
}

const conversations = readConversations();
const requestedId = new URLSearchParams(window.location.search).get('id');
const currentConversation = conversations.find((item) => item.id === requestedId);
const conversationId = currentConversation?.id || (
  window.crypto?.randomUUID ? window.crypto.randomUUID() : `chat-${Date.now()}`
);
const chatMessages = currentConversation ? currentConversation.messages.slice(-100) : [];

function renderHistoryPanel() {
  const savedChats = readConversations().sort((first, second) => (
    (second.updatedAt || '').localeCompare(first.updatedAt || '')
  ));
  historyPanelList.replaceChildren();
  historyPanelEmpty.hidden = savedChats.length > 0;

  savedChats.forEach((conversation) => {
    const link = document.createElement('a');
    link.className = 'history-panel-entry';
    if (conversation.id === conversationId) link.classList.add('current');
    link.href = `/chat?id=${encodeURIComponent(conversation.id)}`;

    const title = document.createElement('span');
    title.className = 'history-panel-entry-title';
    title.textContent = conversation.title || 'Untitled conversation';

    const lastUserMessage = conversation.messages
      .slice()
      .reverse()
      .find((message) => message.role === 'user');
    const preview = document.createElement('span');
    preview.className = 'history-panel-entry-preview';
    const previewText = lastUserMessage?.text || 'Open conversation';
    preview.textContent = previewText.length > 82 ? `${previewText.slice(0, 79)}…` : previewText;

    link.append(title, preview);
    historyPanelList.append(link);
  });
}

function setHistoryPanelOpen(isOpen) {
  historyPanel.classList.toggle('open', isOpen);
  historyPanel.setAttribute('aria-hidden', String(!isOpen));
  historyToggle.setAttribute('aria-expanded', String(isOpen));
  historyToggle.setAttribute('aria-label', isOpen ? 'Close conversation history' : 'Open conversation history');
  historyPanel.inert = !isOpen;
  historyBackdrop.hidden = !isOpen;
  document.body.classList.toggle('history-drawer-open', isOpen);
  if (isOpen) {
    renderHistoryPanel();
    historyClose.focus();
  } else {
    historyToggle.focus();
  }
}

function saveConversation() {
  const userMessages = chatMessages.filter((message) => message.role === 'user');
  if (!userMessages.length) return;

  const conversation = {
    id: conversationId,
    title: userMessages[0].text.slice(0, 64) || 'New conversation',
    updatedAt: new Date().toISOString(),
    messages: chatMessages.slice(-100),
  };
  const updated = readConversations().filter((item) => item.id !== conversationId);
  updated.push(conversation);
  updated.sort((first, second) => second.updatedAt.localeCompare(first.updatedAt));
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(updated.slice(0, 40)));
    renderHistoryPanel();
  } catch {
    setVoiceStatus('This browser could not save the conversation history.', true);
  }
}

function restoreConversation() {
  if (!currentConversation) {
    addMessage(
      'Welcome to AeroBay Aero Explorer, an independent student learning demo. Ask about flight, aircraft, space, or aerospace engineering.',
      'assistant',
      '<p>Welcome to AeroBay Aero Explorer, an independent student learning demo. Ask about flight, aircraft, space, or aerospace engineering.</p>',
    );
    return;
  }

  chatMessages.forEach((message) => addMessage(message.text, message.role, message.html));
  messagesElement.scrollTop = messagesElement.scrollHeight;
}

async function sendMessage(rawMessage) {
  const message = rawMessage.trim();
  if (!message || sendButton.disabled) return;

  chatMessages.push({ role: 'user', text: message });
  addMessage(message, 'user');
  saveConversation();
  sendButton.disabled = true;
  voiceButton.disabled = true;
  const typing = showTyping();

  try {
    const response = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message }),
    });
    const data = await response.json();
    typing.remove();
    if (!response.ok) throw new Error(data.error || 'Something went wrong. Please try again.');

    chatMessages.push({ role: 'assistant', text: data.reply, html: data.reply_html || '' });
    addMessage(data.reply, 'assistant', data.reply_html || '');
    saveConversation();
  } catch (error) {
    typing.remove();
    const errorMessage = error.message || 'I could not connect. Is the Python server running?';
    chatMessages.push({ role: 'assistant', text: errorMessage });
    addMessage(errorMessage, 'assistant');
    saveConversation();
  } finally {
    sendButton.disabled = false;
    voiceButton.disabled = !recognition;
    input.focus();
  }
}

form.addEventListener('submit', (event) => {
  event.preventDefault();
  const message = input.value.trim();
  if (!message) return;
  input.value = '';
  input.style.height = 'auto';
  sendMessage(message);
});

input.addEventListener('input', () => {
  input.style.height = 'auto';
  input.style.height = `${Math.min(input.scrollHeight, 125)}px`;
});
input.addEventListener('keydown', (event) => {
  if (event.key === 'Enter' && !event.shiftKey) {
    event.preventDefault();
    form.requestSubmit();
  }
});

const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
let recognition = null;
let isListening = false;
let finalTranscript = '';
if (Recognition) {
  recognition = new Recognition();
  recognition.lang = navigator.language || 'en-US';
  recognition.continuous = true;
  recognition.interimResults = true;
  recognition.onstart = () => {
    isListening = true;
    voiceButton.classList.add('recording');
    voiceButton.setAttribute('aria-label', 'Stop recording');
    setVoiceStatus('Listening. Tap the microphone again when you have finished speaking.');
  };
  recognition.onresult = (event) => {
    finalTranscript = Array.from(event.results)
      .filter((result) => result.isFinal)
      .map((result) => result[0].transcript.trim())
      .filter(Boolean)
      .join(' ')
      .trim();
    const interimTranscript = Array.from(event.results)
      .filter((result) => !result.isFinal)
      .map((result) => result[0].transcript.trim())
      .filter(Boolean)
      .join(' ')
      .trim();
    const spokenPreview = [finalTranscript, interimTranscript].filter(Boolean).join(' ');
    setVoiceStatus(spokenPreview ? `Listening: “${spokenPreview}”` : 'Listening. Keep speaking, then tap the microphone to finish.');
  };
  recognition.onerror = (event) => {
    const messages = {
      'not-allowed': 'Microphone access was blocked. Allow microphone access in your browser settings.',
      'no-speech': 'No speech was detected. Select the microphone and try again.',
      'audio-capture': 'No microphone was found. Connect a microphone or type your question.',
    };
    setVoiceStatus(messages[event.error] || 'Voice input could not start. You can type your question instead.', true);
    isListening = false;
  };
  recognition.onend = () => {
    isListening = false;
    voiceButton.classList.remove('recording');
    voiceButton.setAttribute('aria-label', 'Speak your question');
    if (finalTranscript) {
      input.value = finalTranscript;
      input.style.height = 'auto';
      input.style.height = `${Math.min(input.scrollHeight, 125)}px`;
      finalTranscript = '';
      setVoiceStatus('Question captured. Sending it now.');
      form.requestSubmit();
    } else if (!voiceStatus.classList.contains('error')) {
      setVoiceStatus('No speech was captured. Tap the microphone and try again.', true);
    }
  };
  voiceButton.addEventListener('click', () => {
    if (isListening) {
      isListening = false;
      setVoiceStatus('Finishing your recording…');
      recognition.stop();
      return;
    }
    finalTranscript = '';
    setVoiceStatus('Starting microphone…');
    try {
      recognition.start();
    } catch {
      isListening = false;
      setVoiceStatus('Voice input is already active. Finish speaking or try again.', true);
    }
  });
} else {
  voiceButton.disabled = true;
  voiceButton.title = 'Voice input is not supported in this browser';
  setVoiceStatus('Voice input is not supported in this browser. You can type your question instead.');
}

window.addEventListener('pagehide', () => {
  if ('speechSynthesis' in window) window.speechSynthesis.cancel();
});

historyToggle.addEventListener('click', () => {
  setHistoryPanelOpen(historyToggle.getAttribute('aria-expanded') !== 'true');
});
historyClose.addEventListener('click', () => setHistoryPanelOpen(false));
historyBackdrop.addEventListener('click', () => setHistoryPanelOpen(false));
document.addEventListener('keydown', (event) => {
  if (event.key === 'Escape' && historyToggle.getAttribute('aria-expanded') === 'true') {
    setHistoryPanelOpen(false);
  }
});

restoreConversation();
renderHistoryPanel();
const startingPrompt = new URLSearchParams(window.location.search).get('prompt');
if (!currentConversation && startingPrompt) {
  input.value = startingPrompt.slice(0, 500);
  input.style.height = 'auto';
  input.style.height = `${Math.min(input.scrollHeight, 125)}px`;
  input.focus();
}
