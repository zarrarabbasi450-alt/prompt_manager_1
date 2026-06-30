import PromptCard from "./PromptCard";

export default function PromptList({
  prompts,
  onExecute,
  onDelete,
  executingId,
}) {
  return (
    <div className="prompt-list">
      {prompts.map(prompt => (
        <PromptCard
          key={prompt.id}
          prompt={prompt}
          onExecute={onExecute}
          onDelete={onDelete}
          executing={executingId === prompt.id}
        />
      ))}
    </div>
  );
}
