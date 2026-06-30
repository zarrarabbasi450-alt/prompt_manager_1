import React, { useEffect, useState } from "react";
import AddReview from "../components/AddReview";
import ReviewList from "../components/ReviewList";
import { deleteReview, fetchReviews } from "../services/reviewService";

export default function ReviewPage() {
  const [reviews, setReviews] = useState([]);
  const [error, setError] = useState(null);
  const [deletingId, setDeletingId] = useState(null);

  const refresh = () => fetchReviews().then(setReviews).catch(setError);

  useEffect(() => {
    refresh();
  }, []);

  const handleDelete = async review => {
    if (!window.confirm(`Delete the review by ${review.reviewer_name}?`)) return;
    setDeletingId(review.id);
    setError(null);
    try {
      await deleteReview(review.id);
      await refresh();
    } catch (err) {
      setError(err);
    } finally {
      setDeletingId(null);
    }
  };

  return (
    <div>
      <AddReview onAdded={refresh} />
      <h3>Reviews</h3>
      {error && (
        <div className="error">
          {error?.response?.data?.detail || error.message}
        </div>
      )}
      <ReviewList
        reviews={reviews}
        onDelete={handleDelete}
        deletingId={deletingId}
      />
    </div>
  );
}
