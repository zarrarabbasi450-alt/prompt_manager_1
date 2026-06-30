# Prompt Manager — Document-Aware Chat

Four FastAPI services and a React frontend for storing prompts, executing
document-aware LLM chats through OpenRouter, tracking token usage, summarizing
conversations, and reviewing immutable prompt/chat snapshots.

## Architecture

```mermaid
flowchart LR
    UI[React frontend :5173] --> PS[prompt-service :8000]
    UI --> FS[file-service :8003]
    UI --> RS[review-service :8001]
    PS -->|async document text| FS
    PS -->|async generate / summarize| LS[llm-service :8002]
    LS -->|async chat completions| OR[OpenRouter]
    RS -->|async prompt / chat snapshot| PS
    FS --> FILES[(PDF/DOCX + extracted text)]
    PS --> DB[(prompts.db)]
    RS --> JSON[(reviews/*.json)]
```

Each service owns its storage. Services communicate only over HTTP. Uploaded
document text is inserted into LLM requests as a protected system context;
OpenRouter's returned usage therefore includes document prompt tokens.

## Setup

Requires Python 3.11+ and Node.js 18+.

1. Copy each `.env.example` to `.env`.
2. Put an OpenRouter key only in `llm-service/.env`.
3. Install dependencies:

```powershell
python -m venv prompt-service/venv
prompt-service/venv/Scripts/pip install -r prompt-service/requirements.txt
python -m venv review-service/venv
review-service/venv/Scripts/pip install -r review-service/requirements.txt
python -m venv llm-service/venv
llm-service/venv/Scripts/pip install -r llm-service/requirements.txt
python -m venv file-service/venv
file-service/venv/Scripts/pip install -r file-service/requirements.txt
cd frontend
npm install
```

Run the services in separate terminals:

```powershell
cd prompt-service
venv/Scripts/uvicorn app.main:app --reload --port 8000
```

```powershell
cd review-service
venv/Scripts/uvicorn app.main:app --reload --port 8001
```

```powershell
cd llm-service
venv/Scripts/uvicorn main:app --reload --port 8002
```

```powershell
cd file-service
venv/Scripts/uvicorn app.main:app --reload --port 8003
```

```powershell
cd frontend
npm run dev
```

Open `http://localhost:5173`.

## Document API

- `POST /api/documents` — multipart PDF/DOCX upload; returns metadata and text
- `GET /api/documents` — list uploaded documents
- `GET /api/documents/{id}` — document metadata
- `GET /api/documents/{id}/text` — extracted text
- `DELETE /api/documents/{id}` — delete original, text, and metadata
- `GET /health` — file-service readiness

Files are limited to 20 MB by default. File extensions and internal signatures
are validated. Scanned/image-only PDFs return `422` because OCR is not part of
this requirement.

## Document-aware chat

The Chats page supports a GPT/Claude-style flow: click **New Chat**, attach a
document, type a question, and press **Send**. This calls:

```json
POST /api/chats
{
  "title": "Attention paper implementation",
  "message": "Generate PyTorch attention code from the attached paper.",
  "document_ids": ["document-uuid"]
}
```

Saved-prompt execution and follow-up payloads also accept `document_ids`:

```json
{
  "content": "Generate PyTorch multi-head attention code.",
  "document_ids": ["another-document-uuid"]
}
```

Attachments remain associated with the chat. On every follow-up,
`prompt-service` obtains their text asynchronously from `file-service` and
prepends it as system context. Chat responses expose attachment metadata so
review snapshots record which documents were used.

## Deletion behavior

- Prompts can be deleted from Workspace or Chats; their linked chats cascade.
- Individual chats can be deleted from the chat list or open chat header.
- Individual review JSON records can be deleted from Reviews.
- Uploaded files can be deleted from the Documents library.
- Deleting a document keeps historical messages, but future turns cannot reload
  that document's context.

## “Attention Is All You Need” review demo

1. Upload the research paper PDF from the Workspace or Chats screen.
2. Attach it and execute a prompt.
3. Ask:

```text
Using the attached “Attention Is All You Need” paper as the primary reference,
generate executable PyTorch code for sinusoidal positional encoding,
scaled dot-product attention, multi-head attention, and a small forward-pass
example. Explain tensor dimensions and connect the implementation to the
paper's equations. Do not invent details not supported by the paper.
```

4. Follow up with:

```text
Add unit tests for output shapes, masking, attention normalization, and
deterministic positional encoding.
```

5. Verify per-response prompt/completion/total tokens and the chat running total.
6. Summarize the chat, then submit it from the Reviews screen.

## Verification

```powershell
python -m compileall -q file-service prompt-service review-service llm-service
cd frontend
npm run build
```

For the live LLM integration, all four services must be running and
`OPENROUTER_API_KEY` must be configured.
