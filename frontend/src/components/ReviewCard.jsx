export default function ReviewCard({ review }) {
  return (
    <div>
      <b>Prompt ID: {review.prompt_id}</b>
      <p>{review.reviewer_name} — {review.score} — {review.feedback}</p>
    </div>
  );
}