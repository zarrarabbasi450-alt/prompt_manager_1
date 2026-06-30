import React, { useEffect, useState } from "react";
import AddPrompt from "../components/AddPrompt";
import DocumentUpload from "../components/DocumentUpload";
import PromptList from "../components/PromptList";
import { executePrompt } from "../services/chatService";
import { deletePrompt, fetchPrompts } from "../services/promptService";

export default function PromptsPage({ onChatStarted }) {
  const [prompts, setPrompts] = useState([]);
  const [executingId, setExecutingId] = useState(null);
  const [error, setError] = useState(null);
  const [documents, setDocuments] = useState([]);

  const refresh = () => fetchPrompts().then(setPrompts).catch(setError);

  useEffect(() => {
    refresh();
  }, []);

  const handleExecute = async (prompt) => {
    setExecutingId(prompt.id);
    setError(null);
    try {
      const chat = await executePrompt(prompt.id, {
        title: prompt.name,
        model: prompt.model_target || undefined,
        document_ids: documents.map(document => document.id),
      });
      setDocuments([]);
      onChatStarted(chat);
    } catch (err) {
      setError(err);
    } finally {
      setExecutingId(null);
    }
  };

  const handleDelete = async prompt => {
    if (!window.confirm(`Delete prompt "${prompt.name}" and all of its chats?`)) {
      return;
    }
    setError(null);
    try {
      await deletePrompt(prompt.id);
      await refresh();
    } catch (err) {
      setError(err);
    }
  };

  return (
    <div>
      <AddPrompt onAdded={refresh} />
      <DocumentUpload
        documents={documents}
        onUploaded={document => setDocuments(items => [...items, document])}
        onRemove={id =>
          setDocuments(items => items.filter(document => document.id !== id))
        }
        disabled={executingId !== null}
      />
      <small>Attached files will be used when you execute a prompt.</small>
      {error && (
        <div className="error">
          {error?.response?.data?.detail || error.message}
        </div>
      )}
      <PromptList
        prompts={prompts}
        onExecute={handleExecute}
        onDelete={handleDelete}
        executingId={executingId}
      />
    </div>
  );
}
