import ReviewCard from "./ReviewCard";

export default function ReviewList({ reviews, onDelete, deletingId }) {
  return (
    <div className="review-list">
      {reviews.map(review => (
        <ReviewCard
          key={review.id}
          review={review}
          onDelete={onDelete}
          deleting={deletingId === review.id}
        />
      ))}
    </div>
  );
}
