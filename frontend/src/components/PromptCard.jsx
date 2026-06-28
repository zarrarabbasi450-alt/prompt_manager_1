export default function PromptCard({ prompt }) {
  return (
    <div>
      <b>ID: {prompt.id} - {prompt.name}</b>
      <p>{prompt.content}</p>
    </div>
  );
}