import React from "react";
import PromptsPage from "./pages/PromptsPage";
import ReviewPage from "./pages/ReviewPage";
import ChatsPage from "./pages/ChatsPage";

export default function App() {
  const [activeTab, setActiveTab] = React.useState("workspace");
  const [activeChat, setActiveChat] = React.useState(null);

  const openChat = (chat) => {
    setActiveChat(chat);
    setActiveTab("chats");
  };

  return (
    <div className="app-container">
      <header className="app-header">
        <h1>Prompt Manager</h1>
        <div className="tabs">
          <button
            className={activeTab === "workspace" ? "active" : ""}
            onClick={() => setActiveTab("workspace")}
          >
            Workspace
          </button>
          <button
            className={activeTab === "reviews" ? "active" : ""}
            onClick={() => setActiveTab("reviews")}
          >
            Reviews
          </button>
          <button
            className={activeTab === "chats" ? "active" : ""}
            onClick={() => setActiveTab("chats")}
          >
            Chats
          </button>
        </div>
      </header>

      <main className="app-main">
        {activeTab === "workspace" && <PromptsPage onChatStarted={openChat} />}
        {activeTab === "reviews" && <ReviewPage />}
        {activeTab === "chats" && <ChatsPage initialChat={activeChat} />}
      </main>
    </div>
  );
}
