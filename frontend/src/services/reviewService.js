import axios from "axios";

const REVIEW_API =
  import.meta.env.VITE_REVIEW_SERVICE_URL ||
  (import.meta.env.PROD ? "" : "http://127.0.0.1:8001");

export const fetchReviews = async (prompt_id = null, chat_id = null) => {
  const res = await axios.get(`${REVIEW_API}/api/reviews`, { params: { prompt_id, chat_id } });
  return res.data;
};

export const addReview = async (review) => {
  const res = await axios.post(`${REVIEW_API}/api/reviews`, review);
  return res.data;
};

export const deleteReview = async (reviewId) => {
  await axios.delete(`${REVIEW_API}/api/reviews/${reviewId}`);
};
