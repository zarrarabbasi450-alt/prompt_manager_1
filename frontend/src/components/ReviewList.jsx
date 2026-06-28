import { useState, useEffect } from "react";
import { getReviews } from "../services/reviewService";
import ReviewCard from "./ReviewCard.jsx";

export default function ReviewList() {
  const [reviews, setReviews] = useState([]);

  useEffect(() => {
    getReviews().then(setReviews);
  }, []);

  return (
    <div>
      {reviews.map(r => <ReviewCard key={r.id} review={r} />)}
    </div>
  );
}