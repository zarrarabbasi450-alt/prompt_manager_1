import axios from "axios";

const PROMPT_API =
  import.meta.env.VITE_PROMPT_SERVICE_URL ||
  (import.meta.env.PROD ? "" : "http://127.0.0.1:8000");

export const executePrompt = async (promptId, chatData) => {
  const res = await axios.post(`${PROMPT_API}/api/prompts/${promptId}/execute`, chatData);
  return res.data;
};

export const startChat = async (chatData) => {
  const res = await axios.post(`${PROMPT_API}/api/chats`, chatData);
  return res.data;
};

export const fetchChats = async (prompt_id = null) => {
  const res = await axios.get(`${PROMPT_API}/api/chats`, { params: { prompt_id } });
  return res.data;
};

export const getChat = async (chatId) => {
  const res = await axios.get(`${PROMPT_API}/api/chats/${chatId}`);
  return res.data;
};

export const continueChat = async (chatId, message) => {
  const res = await axios.post(`${PROMPT_API}/api/chats/${chatId}/messages`, message);
  return res.data;
};

export const summarizeChat = async (chatId) => {
  const res = await axios.post(`${PROMPT_API}/api/chats/${chatId}/summary`);
  return res.data;
};

export const deleteChat = async (chatId) => {
  await axios.delete(`${PROMPT_API}/api/chats/${chatId}`);
};
