import axios from "axios";

const FILE_API =
  import.meta.env.VITE_FILE_SERVICE_URL ||
  (import.meta.env.PROD ? "" : "http://127.0.0.1:8003");

export async function uploadDocument(file, onProgress) {
  const form = new FormData();
  form.append("file", file);
  const response = await axios.post(`${FILE_API}/api/documents`, form, {
    onUploadProgress: event => {
      if (event.total && onProgress) {
        onProgress(Math.round((event.loaded * 100) / event.total));
      }
    },
  });
  return response.data;
}

export async function fetchDocuments() {
  const response = await axios.get(`${FILE_API}/api/documents`);
  return response.data;
}

export async function deleteDocument(documentId) {
  await axios.delete(`${FILE_API}/api/documents/${documentId}`);
}

