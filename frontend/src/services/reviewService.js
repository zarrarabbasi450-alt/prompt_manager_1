import axios from "axios";
const API_URL = "http://127.0.0.1:8001/api";

export const createReview = async (data) => {
  const res = await axios.post(`${API_URL}/reviews`, data);
  return res.data;
};

export const getPromptsForReview = async () => {
  const res = await axios.get("http://127.0.0.1:8000/api/prompts");
  return res.data;
};

export const getReviews = async () => {
  const res = await axios.get(`${API_URL}/reviews`);
  return res.data;
};