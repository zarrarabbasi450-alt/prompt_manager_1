import axios from "axios";
const API_URL = "http://127.0.0.1:8000/api";

export const createPrompt = async (data) => {
  const res = await axios.post(`${API_URL}/prompts`, data);
  return res.data;
};

export const getPrompts = async () => {
  const res = await axios.get(`${API_URL}/prompts`);
  return res.data;
};