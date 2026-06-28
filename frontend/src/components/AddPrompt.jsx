import { useState } from "react";
import { createPrompt } from "../services/promptService";

export default function AddPrompt() {
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [content, setContent] = useState("");
  const [tags, setTags] = useState("");
  const [modelTarget, setModelTarget] = useState("");

  const handleAddPrompt = async () => {
    await createPrompt({ name, description, content, tags, model_target: modelTarget });
    setName(""); setDescription(""); setContent(""); setTags(""); setModelTarget("");
    window.location.reload(); // refresh the list
  };

  return (
    <div>
      <input placeholder="Prompt Name" value={name} onChange={e => setName(e.target.value)} />
      <input placeholder="Description" value={description} onChange={e => setDescription(e.target.value)} />
      <textarea placeholder="Prompt Content" value={content} onChange={e => setContent(e.target.value)} />
      <input placeholder="Tags" value={tags} onChange={e => setTags(e.target.value)} />
      <input placeholder="Model Target" value={modelTarget} onChange={e => setModelTarget(e.target.value)} />
      <button onClick={handleAddPrompt}>Add Prompt</button>
    </div>
  );
}