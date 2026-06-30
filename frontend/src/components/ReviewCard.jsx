export default function ReviewCard({ review, onDelete, deleting }) {
  return (
    <div className="review-card">
      <p><b>{review.reviewer_name}</b> ({review.score}/5)</p>
      <small>{review.target_type}: {review.chat_id || review.prompt_id}</small>
      <p>{review.feedback}</p>
      <button
        className="danger-button"
        disabled={deleting}
        onClick={() => onDelete(review)}
      >
        {deleting ? "Deleting…" : "Delete"}
      </button>
    </div>
  );
}
