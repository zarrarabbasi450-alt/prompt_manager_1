import React from "react";
import AddPrompt from "../components/AddPrompt.jsx";
import AddReview from "../components/AddReview.jsx";
import PromptList from "../components/PromptList.jsx";
import ReviewList from "../components/ReviewList.jsx";

export default function PromptsPage() {
  return (
    <div>
      <h2>Prompt Service</h2>
      <AddPrompt />
      <PromptList />
      <h2>Review Service</h2>
      <AddReview />
      <ReviewList />
    </div>
  );
}