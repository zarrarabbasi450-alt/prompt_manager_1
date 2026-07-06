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


def _migrate_messages_for_system_role(db: sqlite3.Connection) -> None:
    schema = db.execute(
        "SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'messages'"
    ).fetchone()
    if schema and "'system'" not in schema["sql"]:
        db.execute("PRAGMA foreign_keys = OFF")
        try:
            db.executescript(
                """
                BEGIN;
                DROP INDEX IF EXISTS idx_messages_chat_created;
                ALTER TABLE messages RENAME TO messages_legacy;

                CREATE TABLE messages (
                    id TEXT PRIMARY KEY,
                    chat_id TEXT NOT NULL,
                    role TEXT NOT NULL
                        CHECK (role IN ('system', 'user', 'assistant')),
                    content TEXT NOT NULL,
                    prompt_tokens INTEGER NOT NULL DEFAULT 0,
                    completion_tokens INTEGER NOT NULL DEFAULT 0,
                    total_tokens INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (chat_id) REFERENCES chats(id) ON DELETE CASCADE
                );

                INSERT INTO messages
                    (id, chat_id, role, content, prompt_tokens, completion_tokens,
                     total_tokens, created_at)
                SELECT id, chat_id, role, content, prompt_tokens, completion_tokens,
                       total_tokens, created_at
                FROM messages_legacy;

                DROP TABLE messages_legacy;
                CREATE INDEX idx_messages_chat_created
                    ON messages(chat_id, created_at);
                COMMIT;
                """
            )
        finally:
            db.execute("PRAGMA foreign_keys = ON")

    # Chats created from saved prompt templates historically stored their first
    # message as a user message. Correct those rows so subsequent LLM calls also
    # send the template with the system role.
    db.execute(
        """
        UPDATE messages
        SET role = 'system'
        WHERE id IN (
            SELECT first_message.id
            FROM messages AS first_message
            JOIN chats ON chats.id = first_message.chat_id
            WHERE chats.prompt_id != -1
              AND first_message.rowid = (
                  SELECT candidate.rowid
                  FROM messages AS candidate
                  WHERE candidate.chat_id = first_message.chat_id
                  ORDER BY candidate.created_at, candidate.rowid
                  LIMIT 1
              )
        )
        """
    )
    db.commit()


def _migrate_chats_for_deferred_execution(db: sqlite3.Connection) -> None:
    columns = {
        row["name"] for row in db.execute("PRAGMA table_info(chats)").fetchall()
    }
    if "model" not in columns:
        db.execute("ALTER TABLE chats ADD COLUMN model TEXT NOT NULL DEFAULT ''")
        db.commit()


def _migrate_invalid_model_ids(db: sqlite3.Connection) -> None:
    """Clear legacy aliases so requests fall back to llm-service's default."""
    db.execute(
        """
        UPDATE prompts
        SET model_target = ''
        WHERE TRIM(model_target) != ''
          AND INSTR(model_target, '/') = 0
        """
    )
    db.execute(
        """
        UPDATE chats
        SET model = ''
        WHERE TRIM(model) != ''
          AND INSTR(model, '/') = 0
        """
    )
    db.commit()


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
                model TEXT NOT NULL DEFAULT '',
                total_tokens INTEGER NOT NULL DEFAULT 0,
                summary TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (prompt_id) REFERENCES prompts(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS messages (
                id TEXT PRIMARY KEY,
                chat_id TEXT NOT NULL,
                role TEXT NOT NULL CHECK (role IN ('system', 'user', 'assistant')),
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
        _migrate_chats_for_deferred_execution(db)
        _migrate_invalid_model_ids(db)
        _migrate_messages_for_system_role(db)
