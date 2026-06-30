import React, { useEffect, useState } from "react";
import {
  deleteDocument,
  fetchDocuments,
} from "../services/documentService";

export default function DocumentLibrary() {
  const [documents, setDocuments] = useState([]);
  const [error, setError] = useState("");
  const [deletingId, setDeletingId] = useState(null);

  const refresh = () =>
    fetchDocuments()
      .then(setDocuments)
      .catch(err =>
        setError(err?.response?.data?.detail || "Could not load documents")
      );

  useEffect(() => {
    refresh();
  }, []);

  const handleDelete = async document => {
    const warning =
      `Delete "${document.filename}" permanently? ` +
      "Existing chats remain, but future turns cannot read this file.";
    if (!window.confirm(warning)) return;
    setDeletingId(document.id);
    setError("");
    try {
      await deleteDocument(document.id);
      setDocuments(items => items.filter(item => item.id !== document.id));
    } catch (err) {
      setError(err?.response?.data?.detail || "Could not delete document");
    } finally {
      setDeletingId(null);
    }
  };

  return (
    <div className="document-library">
      <div className="section-heading">
        <h3>Documents</h3>
        <button type="button" onClick={refresh}>Refresh</button>
      </div>
      {documents.map(document => (
        <div className="document-library-item" key={document.id}>
          <span title={document.filename}>📄 {document.filename}</span>
          <button
            type="button"
            className="danger-button"
            disabled={deletingId === document.id}
            onClick={() => handleDelete(document)}
          >
            Delete
          </button>
        </div>
      ))}
      {error && <div className="error">{error}</div>}
    </div>
  );
}
