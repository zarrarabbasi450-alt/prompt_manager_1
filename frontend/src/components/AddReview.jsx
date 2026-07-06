import React, { useEffect, useState } from "react";
import MarkdownContent from "./MarkdownContent";
import { fetchPrompts } from "../services/promptService";
import { addReview } from "../services/reviewService";
import { fetchChats, getChat } from "../services/chatService";

export default function AddReview({ onAdded }) {
  const [targetType, setTargetType] = useState("prompt");
  const [promptId, setPromptId] = useState("");
  const [chatId, setChatId] = useState("");
  const [prompts, setPrompts] = useState([]);
  const [chats, setChats] = useState([]);
  const [chatPreview, setChatPreview] = useState(null);
  const [reviewer, setReviewer] = useState("");
  const [score, setScore] = useState(1);
  const [feedback, setFeedback] = useState("");
  const [error, setError] = useState(null);

  useEffect(() => {
    Promise.all([fetchPrompts(), fetchChats()])
      .then(([promptItems, chatItems]) => {
        setPrompts(promptItems);
        setChats(chatItems);
      })
      .catch(setError);
  }, []);

  useEffect(() => {
    if (targetType === "chat" && chatId) {
      getChat(chatId).then(setChatPreview).catch(setError);
    } else {
      setChatPreview(null);
    }
  }, [targetType, chatId]);

  const handleSubmit = async () => {
    const targetId = targetType === "prompt" ? promptId : chatId;
    if (!targetId || !reviewer.trim()) return;
    setError(null);
    try {
      await addReview({
        target_type: targetType,
        ...(targetType === "prompt"
          ? { prompt_id: promptId }
          : { chat_id: chatId }),
        reviewer_name: reviewer.trim(),
        score,
        feedback,
      });
      onAdded();
      setReviewer("");
      setScore(1);
      setFeedback("");
    } catch (err) {
      setError(err);
    }
  };

  return (
    <div className="add-review">
      <select value={targetType} onChange={event => setTargetType(event.target.value)}>
        <option value="prompt">Prompt</option>
        <option value="chat">Chat</option>
      </select>
      {targetType === "prompt" ? (
        <select value={promptId} onChange={event => setPromptId(event.target.value)}>
          <option value="">Select Prompt</option>
          {prompts.map(prompt => (
            <option key={prompt.id} value={prompt.id}>{prompt.name}</option>
          ))}
        </select>
      ) : (
        <select value={chatId} onChange={event => setChatId(event.target.value)}>
          <option value="">Select Chat</option>
          {chats.map(chat => (
            <option key={chat.id} value={chat.id}>{chat.title}</option>
          ))}
        </select>
      )}
      <input
        placeholder="Reviewer Name"
        value={reviewer}
        onChange={event => setReviewer(event.target.value)}
      />
      <input
        type="number"
        value={score}
        min={1}
        max={5}
        onChange={event => setScore(Number(event.target.value))}
      />
      <input
        placeholder="Feedback"
        value={feedback}
        onChange={event => setFeedback(event.target.value)}
      />
      <button onClick={handleSubmit}>Add Review</button>
      {error && (
        <div className="error">{error?.response?.data?.detail || error.message}</div>
      )}
      {chatPreview && (
        <div className="review-chat-preview">
          <strong>Conversation preview</strong>
          {(chatPreview.documents || []).map(document => (
            <p key={document.id}>📄 {document.filename}</p>
          ))}
          {chatPreview.messages.map(message => (
            <div className="review-preview-message" key={message.id}>
              <b>{message.role}:</b>
              {message.role === "assistant" ? (
                <MarkdownContent>{message.content}</MarkdownContent>
              ) : (
                <div className="plain-message-content">{message.content}</div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
