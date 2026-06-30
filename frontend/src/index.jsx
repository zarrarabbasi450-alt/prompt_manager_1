import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App";
import "./styles/App.css";
import ErrorBoundary from "./ErrorBoundary";

// Global error overlay so uncaught errors also display in DOM
window.addEventListener("error", (ev) => {
  const existing = document.getElementById("global-error-overlay");
  if (existing) return;
  const overlay = document.createElement("div");
  overlay.id = "global-error-overlay";
  overlay.style.position = "fixed";
  overlay.style.left = "10px";
  overlay.style.right = "10px";
  overlay.style.top = "10px";
  overlay.style.padding = "12px";
  overlay.style.background = "#fff1f2";
  overlay.style.color = "#991b1b";
  overlay.style.border = "1px solid #fecaca";
  overlay.style.zIndex = 99999;
  overlay.innerText = `Uncaught error: ${ev.message || ev.error}`;
  document.body.appendChild(overlay);
});

ReactDOM.createRoot(document.getElementById("root")).render(
  <ErrorBoundary>
    <App />
  </ErrorBoundary>
);