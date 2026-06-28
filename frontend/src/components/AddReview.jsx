import { useState, useEffect } from "react";
import { createReview, getPromptsForReview } from "../services/reviewService";

export default function AddReview() {
  const [prompts, setPrompts] = useState([]);
  const [promptId, setPromptId] = useState("");
  const [reviewerName, setReviewerName] = useState("");
  const [score, setScore] = useState(0);
  const [feedback, setFeedback] = useState("");

  useEffect(() => {
    getPromptsForReview().then(setPrompts);
  }, []);

  const handleAddReview = async () => {
    if (!promptId) return alert("Select a prompt");
    await createReview({ prompt_id: Number(promptId), reviewer_name: reviewerName, score, feedback });
    setReviewerName(""); setScore(0); setFeedback("");
    window.location.reload();
  };

  return (
    <div>
      <select value={promptId} onChange={e => setPromptId(e.target.value)}>
        <option value="">Select Prompt</option>
        {prompts.map(p => <option key={p.id} value={p.id}>{p.id} - {p.name}</option>)}
      </select>
      <input placeholder="Reviewer Name" value={reviewerName} onChange={e => setReviewerName(e.target.value)} />
      <input type="number" placeholder="Score" value={score} onChange={e => setScore(Number(e.target.value))} />
      <input placeholder="Feedback" value={feedback} onChange={e => setFeedback(e.target.value)} />
      <button onClick={handleAddReview}>Add Review</button>
    </div>
  );
}