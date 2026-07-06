import React, { useState } from "react";
import { addPrompt } from "../services/promptService";

export default function AddPrompt({ onAdded }) {
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [content, setContent] = useState("");
  const [tags, setTags] = useState("");
  const [modelTarget, setModelTarget] = useState("");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async () => {
    if (!name.trim() || !content.trim()) {
      setError("Prompt name and content are required.");
      return;
    }
    if (modelTarget.trim() && !modelTarget.trim().includes("/")) {
      setError(
        "Model Target must be a full OpenRouter model ID, such as openai/gpt-4o-mini, or blank."
      );
      return;
    }
    setSaving(true);
    setError("");
    try {
      const newPrompt = {
        name: name.trim(),
        description: description.trim(),
        content: content.trim(),
        tags: tags.trim(),
        model_target: modelTarget.trim(),
      };
      await addPrompt(newPrompt);
      await onAdded();
      setName(""); setDescription(""); setContent(""); setTags(""); setModelTarget("");
    } catch (err) {
      setError(err?.response?.data?.detail || err.message || "Failed to add prompt.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="add-prompt">
      <input placeholder="Prompt Name" value={name} onChange={e => setName(e.target.value)} />
      <input placeholder="Description" value={description} onChange={e => setDescription(e.target.value)} />
      <textarea placeholder="Prompt Content" value={content} onChange={e => setContent(e.target.value)} />
      <input placeholder="Tags" value={tags} onChange={e => setTags(e.target.value)} />
      <input
        placeholder="Model Target (openai/gpt-4o-mini or blank)"
        value={modelTarget}
        onChange={e => setModelTarget(e.target.value)}
      />
      <button disabled={saving} onClick={handleSubmit}>
        {saving ? "Adding…" : "Add Prompt"}
      </button>
      {error && <div className="error">{error}</div>}
    </div>
  );
}
