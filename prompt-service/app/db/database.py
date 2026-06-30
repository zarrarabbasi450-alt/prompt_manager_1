import os
import sqlite3
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./prompts.db")


def _database_path() -> str:
    prefix = "sqlite:///"
    if DATABASE_URL.startswith(prefix):
        raw_path = DATABASE_URL[len(prefix):]
        path = Path(raw_path).expanduser()
        if not path.is_absolute():
            path = Path(__file__).resolve().parents[2] / path
        return str(path.resolve())

    # Week 1 installations may still have a PostgreSQL DATABASE_URL. Week 2
    # deliberately uses an isolated SQLite store, so keep the old value from
    # preventing startup while allowing an explicit local path override.
    fallback = os.getenv("SQLITE_DATABASE_PATH", "prompts.db")
    path = Path(fallback).expanduser()
    if not path.is_absolute():
        path = Path(__file__).resolve().parents[2] / path
    return str(path.resolve())


def connect() -> sqlite3.Connection:
    path = Path(_database_path())
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, check_same_thread=False, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_database() -> None:
    with connect() as db:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS prompts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                content TEXT NOT NULL,
                tags TEXT NOT NULL DEFAULT '',
                model_target TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS chats (
                id TEXT PRIMARY KEY,
                prompt_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                total_tokens INTEGER NOT NULL DEFAULT 0,
                summary TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (prompt_id) REFERENCES prompts(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS messages (
                id TEXT PRIMARY KEY,
                chat_id TEXT NOT NULL,
                role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
                content TEXT NOT NULL,
                prompt_tokens INTEGER NOT NULL DEFAULT 0,
                completion_tokens INTEGER NOT NULL DEFAULT 0,
                total_tokens INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                FOREIGN KEY (chat_id) REFERENCES chats(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS chat_documents (
                chat_id TEXT NOT NULL,
                document_id TEXT NOT NULL,
                filename TEXT NOT NULL,
                extension TEXT NOT NULL,
                character_count INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (chat_id, document_id),
                FOREIGN KEY (chat_id) REFERENCES chats(id) ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_chats_prompt_id ON chats(prompt_id);
            CREATE INDEX IF NOT EXISTS idx_messages_chat_created
                ON messages(chat_id, created_at);
            CREATE INDEX IF NOT EXISTS idx_chat_documents_chat_id
                ON chat_documents(chat_id);

            INSERT OR IGNORE INTO prompts
                (id, name, description, content, tags, model_target, created_at, updated_at)
            VALUES
                (-1, 'Document Chat', 'Internal prompt for document-first chats',
                 'Use the attached document to answer the user.', 'internal', '',
                 '1970-01-01T00:00:00+00:00', '1970-01-01T00:00:00+00:00');
            """
        )
