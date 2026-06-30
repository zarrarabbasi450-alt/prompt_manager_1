export default function PromptCard({
  prompt,
  onExecute,
  onDelete,
  executing,
}) {
  return (
    <div className="prompt-card">
      <h3>{prompt.name}</h3>
      <p>{prompt.description}</p>
      <small>{prompt.tags}</small>
      <div className="item-actions">
        <button disabled={executing} onClick={() => onExecute(prompt)}>
          {executing ? "Executing…" : "Execute"}
        </button>
        <button
          className="danger-button"
          disabled={executing}
          onClick={() => onDelete(prompt)}
        >
          Delete
        </button>
      </div>
    </div>
  );
}
