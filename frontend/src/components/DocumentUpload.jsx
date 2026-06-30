import React, { useRef, useState } from "react";
import { uploadDocument } from "../services/documentService";

export default function DocumentUpload({
  documents,
  onUploaded,
  onRemove,
  disabled = false,
}) {
  const inputRef = useRef(null);
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState("");

  const handleFile = async event => {
    const file = event.target.files?.[0];
    event.target.value = "";
    if (!file) return;
    setUploading(true);
    setProgress(0);
    setError("");
    try {
      onUploaded(await uploadDocument(file, setProgress));
    } catch (err) {
      setError(err?.response?.data?.detail || "Document upload failed");
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="document-upload">
      <input
        ref={inputRef}
        className="document-input"
        type="file"
        accept=".pdf,.docx"
        disabled={disabled || uploading}
        onChange={handleFile}
      />
      <button
        type="button"
        disabled={disabled || uploading}
        onClick={() => inputRef.current?.click()}
      >
        {uploading ? `Uploading ${progress}%` : "Attach PDF or DOCX"}
      </button>
      <div className="document-chips">
        {documents.map(document => (
          <span className="document-chip" key={document.id}>
            <span>📄 {document.filename}</span>
            {onRemove && (
              <button
                type="button"
                aria-label={`Remove ${document.filename}`}
                onClick={() => onRemove(document.id)}
              >
                ×
              </button>
            )}
          </span>
        ))}
      </div>
      {documents.map(document => (
        document.text && (
          <details className="extracted-preview" key={`${document.id}-preview`}>
            <summary>
              Extracted text — {document.filename} ({document.character_count} characters)
            </summary>
            <pre>
              {document.text.slice(0, 4000)}
              {document.text.length > 4000 ? "\n\n… preview truncated" : ""}
            </pre>
          </details>
        )
      ))}
      {error && <div className="error">{error}</div>}
    </div>
  );
}
