import React, { useEffect, useState } from "react";
import DocumentLibrary from "../components/DocumentLibrary";
import DocumentUpload from "../components/DocumentUpload";
import MarkdownContent from "../components/MarkdownContent";
import TokenDisplay from "../components/TokenDisplay";
import { deletePrompt, fetchPrompts } from "../services/promptService";
import {
  continueChat,
  deleteChat,
  executePrompt,
  fetchChats,
  getChat,
  startChat,
  summarizeChat,
} from "../services/chatService";

export default function ChatsPage({ initialChat }) {
  const [prompts, setPrompts] = useState([]);
  const [chats, setChats] = useState([]);
  const [selectedChat, setSelectedChat] = useState(initialChat);
  const [pendingDocuments, setPendingDocuments] = useState([]);
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);

  const refreshChats = () => fetchChats().then(setChats);
  const refreshPrompts = () => fetchPrompts().then(setPrompts);
  const removePending = id =>
    setPendingDocuments(items => items.filter(item => item.id !== id));

  useEffect(() => {
    refreshPrompts().catch(setError);
    refreshChats().catch(setError);
  }, []);

  useEffect(() => {
    if (initialChat) {
      setSelectedChat(initialChat);
      refreshChats().catch(setError);
    }
  }, [initialChat]);

  const handleExecute = async prompt => {
    setBusy(true);
    setError(null);
    try {
      const chat = await executePrompt(prompt.id, {
        title: prompt.name,
        model: prompt.model_target || undefined,
        document_ids: pendingDocuments.map(document => document.id),
      });
      setSelectedChat(chat);
      setPendingDocuments([]);
      await refreshChats();
    } catch (err) {
      setError(err);
    } finally {
      setBusy(false);
    }
  };

  const openChat = async chatId => {
    setError(null);
    try {
      setSelectedChat(await getChat(chatId));
      setPendingDocuments([]);
    } catch (err) {
      setError(err);
    }
  };

  const handleSend = async text => {
    if (!text.trim()) return;
    setBusy(true);
    setError(null);
    try {
      const payload = {
        content: text.trim(),
        document_ids: pendingDocuments.map(document => document.id),
      };
      const updated = selectedChat
        ? await continueChat(selectedChat.id, {
            role: "user",
            ...payload,
          })
        : await startChat({
            message: payload.content,
            document_ids: payload.document_ids,
          });
      setSelectedChat(updated);
      setPendingDocuments([]);
      await refreshChats();
    } catch (err) {
      setError(err);
    } finally {
      setBusy(false);
    }
  };

  const handleSummarize = async () => {
    if (!selectedChat) return;
    setBusy(true);
    setError(null);
    try {
      const result = await summarizeChat(selectedChat.id);
      setSelectedChat(current => ({ ...current, summary: result.summary }));
      await refreshChats();
    } catch (err) {
      setError(err);
    } finally {
      setBusy(false);
    }
  };

  const handleDeleteChat = async chat => {
    if (!window.confirm(`Delete chat "${chat.title}" permanently?`)) return;
    setBusy(true);
    setError(null);
    try {
      await deleteChat(chat.id);
      if (selectedChat?.id === chat.id) {
        setSelectedChat(null);
      }
      await refreshChats();
    } catch (err) {
      setError(err);
    } finally {
      setBusy(false);
    }
  };

  const handleDeletePrompt = async prompt => {
    if (!window.confirm(`Delete prompt "${prompt.name}" and all of its chats?`)) {
      return;
    }
    setBusy(true);
    setError(null);
    try {
      await deletePrompt(prompt.id);
      if (selectedChat?.prompt_id === prompt.id) {
        setSelectedChat(null);
      }
      await Promise.all([refreshPrompts(), refreshChats()]);
    } catch (err) {
      setError(err);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="chats-page">
      <aside className="left-pane">
        <button
          type="button"
          className="new-chat-button"
          disabled={busy}
          onClick={() => {
            setSelectedChat(null);
            setPendingDocuments([]);
            setError(null);
          }}
        >
          + New Chat
        </button>

        <h3>Prompts</h3>
        {prompts.map(prompt => (
          <div key={prompt.id} className="prompt-item">
            <b>{prompt.name}</b>
            <div className="item-actions">
              <button disabled={busy} onClick={() => handleExecute(prompt)}>
                Execute
              </button>
              <button
                className="danger-button"
                disabled={busy}
                onClick={() => handleDeletePrompt(prompt)}
              >
                Delete
              </button>
            </div>
          </div>
        ))}

        <h3>Chats</h3>
        {chats.map(chat => (
          <div className="chat-list-row" key={chat.id}>
            <button
              type="button"
              className="chat-item"
              onClick={() => openChat(chat.id)}
            >
              <b>{chat.title}</b>
              <span>{chat.total_tokens} tokens</span>
            </button>
            <button
              type="button"
              className="danger-button compact-button"
              disabled={busy}
              onClick={() => handleDeleteChat(chat)}
            >
              Delete
            </button>
          </div>
        ))}
        <DocumentLibrary />
      </aside>

      <section className="right-pane">
        {error && (
          <div className="error">
            {error?.response?.data?.detail || error.message}
          </div>
        )}
        {selectedChat ? (
          <>
            <div className="chat-header-row">
              <h3>{selectedChat.title}</h3>
              <button
                className="danger-button"
                disabled={busy}
                onClick={() => handleDeleteChat(selectedChat)}
              >
                Delete Chat
              </button>
            </div>
            <TokenDisplay tokens={selectedChat.total_tokens} />
            <div className="document-chips">
              {(selectedChat.documents || []).map(document => (
                <span className="document-chip" key={document.id}>
                  📄 {document.filename}
                </span>
              ))}
            </div>
            {busy && <div className="loading">Waiting for the model…</div>}
            {selectedChat.summary && (
              <div className="chat-summary">
                <b>Summary:</b> {selectedChat.summary}
              </div>
            )}
            <div className="messages">
              {selectedChat.messages.map(message => (
                <div key={message.id} className={`message ${message.role}`}>
                  <b>{message.role}:</b>
                  {message.role === "assistant" ? (
                    <MarkdownContent>{message.content}</MarkdownContent>
                  ) : (
                    <div className="plain-message-content">{message.content}</div>
                  )}
                  {message.role === "assistant" && (
                    <small className="message-tokens">
                      {message.total_tokens} tokens ({message.prompt_tokens} prompt
                      {" + "}
                      {message.completion_tokens} completion)
                    </small>
                  )}
                </div>
              ))}
            </div>
          </>
        ) : (
          <div className="new-chat-empty">
            <h3>Start a document chat</h3>
            <p>Attach a PDF or DOCX, ask a question, and press Send.</p>
          </div>
        )}
        <div className="composer-panel">
          <DocumentUpload
            documents={pendingDocuments}
            onUploaded={document =>
              setPendingDocuments(items => [...items, document])
            }
            onRemove={removePending}
            disabled={busy}
          />
          <SendBox onSend={handleSend} disabled={busy} />
          {selectedChat && (
            <button disabled={busy} onClick={handleSummarize}>
              Summarize
            </button>
          )}
        </div>
      </section>
    </div>
  );
}

function SendBox({ onSend, disabled }) {
  const [text, setText] = useState("");
  const send = () => {
    if (!text.trim()) return;
    onSend(text);
    setText("");
  };
  return (
    <div className="send-box">
      <input
        disabled={disabled}
        value={text}
        onChange={event => setText(event.target.value)}
        onKeyDown={event => {
          if (event.key === "Enter") send();
        }}
        placeholder="Ask about the attached document"
      />
      <button disabled={disabled || !text.trim()} onClick={send}>
        Send
      </button>
    </div>
  );
}
