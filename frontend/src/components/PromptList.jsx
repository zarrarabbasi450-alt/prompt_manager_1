import { useState, useEffect } from "react";
import { getPrompts } from "../services/promptService";
import PromptCard from "./PromptCard.jsx";

export default function PromptList() {
  const [prompts, setPrompts] = useState([]);

  useEffect(() => {
    getPrompts().then(setPrompts);
  }, []);

  return (
    <div>
      {prompts.map(p => <PromptCard key={p.id} prompt={p} />)}
    </div>
  );
}