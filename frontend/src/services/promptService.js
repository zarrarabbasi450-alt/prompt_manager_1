import axios from "axios";

const PROMPT_API =
  import.meta.env.VITE_PROMPT_SERVICE_URL ||
  (import.meta.env.PROD ? "" : "http://127.0.0.1:8000");

export const fetchPrompts = async () => {
  const res = await axios.get(`${PROMPT_API}/api/prompts`);
  return res.data;
};

export const addPrompt = async (prompt) => {
  const res = await axios.post(`${PROMPT_API}/api/prompts`, prompt);
  return res.data;
};

export const deletePrompt = async (promptId) => {
  await axios.delete(`${PROMPT_API}/api/prompts/${promptId}`);
};
