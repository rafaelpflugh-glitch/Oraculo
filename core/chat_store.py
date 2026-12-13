# -*- coding: utf-8 -*-
"""
ORÁCULO // sIC mAGUS tECHNOMANCER — PERSISTÊNCIA DE CONVERSAS (SQLite)
Salva sessões, mensagens e passos de ferramentas para que dar F5 nunca apague o histórico.
"""

import json
import os
import sqlite3
import threading
import time
import uuid
from typing import Any, Dict, List, Optional

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEMORY_DIR = os.path.join(ROOT_DIR, "memory")
CHAT_DB_PATH = os.path.join(MEMORY_DIR, "magus_chats.db")


class ChatStore:
    def __init__(self, db_path: str = CHAT_DB_PATH):
        self.db_path = db_path
        self._lock = threading.Lock()
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._lock:
            with self._connect() as conn:
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS sessions (
                        id TEXT PRIMARY KEY,
                        title TEXT NOT NULL,
                        workspace TEXT DEFAULT '',
                        created_at REAL NOT NULL,
                        updated_at REAL NOT NULL
                    )
                    """
                )
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS messages (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        session_id TEXT NOT NULL,
                        role TEXT NOT NULL,
                        content TEXT NOT NULL,
                        agent TEXT DEFAULT '',
                        model TEXT DEFAULT '',
                        elapsed_s REAL DEFAULT 0.0,
                        steps_json TEXT DEFAULT '[]',
                        created_at REAL NOT NULL,
                        FOREIGN KEY (session_id) REFERENCES sessions(id) ON DELETE CASCADE
                    )
                    """
                )
                conn.execute("CREATE INDEX IF NOT EXISTS idx_msg_session ON messages(session_id, id)")
                conn.commit()

    def list_sessions(self, limit: int = 50) -> List[Dict[str, Any]]:
        with self._lock:
            with self._connect() as conn:
                rows = conn.execute(
                    """
                    SELECT s.id, s.title, s.workspace, s.created_at, s.updated_at,
                           COUNT(m.id) AS message_count
                    FROM sessions s
                    LEFT JOIN messages m ON m.session_id = s.id
                    GROUP BY s.id
                    ORDER BY s.updated_at DESC
                    LIMIT ?
                    """,
                    (limit,),
                ).fetchall()
        return [dict(r) for r in rows]

    def create_session(self, title: str = "Nova conversa", workspace: str = "") -> Dict[str, Any]:
        sid = uuid.uuid4().hex[:12]
        now = time.time()
        clean_title = (title or "Nova conversa").strip()[:80]
        with self._lock:
            with self._connect() as conn:
                conn.execute(
                    "INSERT INTO sessions (id, title, workspace, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                    (sid, clean_title, workspace, now, now),
                )
                conn.commit()
        return {
            "id": sid,
            "title": clean_title,
            "workspace": workspace,
            "created_at": now,
            "updated_at": now,
            "message_count": 0,
            "messages": [],
        }

    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            with self._connect() as conn:
                row = conn.execute(
                    "SELECT id, title, workspace, created_at, updated_at FROM sessions WHERE id = ?",
                    (session_id,),
                ).fetchone()
                if not row:
                    return None
                msgs = conn.execute(
                    """
                    SELECT id, role, content, agent, model, elapsed_s, steps_json, created_at
                    FROM messages
                    WHERE session_id = ?
                    ORDER BY id ASC
                    """,
                    (session_id,),
                ).fetchall()
        parsed_msgs = []
        for m in msgs:
            d = dict(m)
            try:
                d["steps"] = json.loads(d.pop("steps_json", "[]") or "[]")
            except Exception:
                d["steps"] = []
            parsed_msgs.append(d)
        sess = dict(row)
        sess["messages"] = parsed_msgs
        sess["message_count"] = len(parsed_msgs)
        return sess

    def ensure_session(self, session_id: Optional[str], workspace: str = "") -> Dict[str, Any]:
        if session_id:
            existing = self.get_session(session_id)
            if existing:
                return existing
        return self.create_session(workspace=workspace)

    def rename_session(self, session_id: str, title: str) -> bool:
        clean = (title or "").strip()[:80]
        if not clean:
            return False
        with self._lock:
            with self._connect() as conn:
                cur = conn.execute(
                    "UPDATE sessions SET title = ?, updated_at = ? WHERE id = ?",
                    (clean, time.time(), session_id),
                )
                conn.commit()
                return cur.rowcount > 0

    def delete_session(self, session_id: str) -> bool:
        with self._lock:
            with self._connect() as conn:
                conn.execute("DELETE FROM messages WHERE session_id = ?", (session_id,))
                cur = conn.execute("DELETE FROM sessions WHERE id = ?", (session_id,))
                conn.commit()
                return cur.rowcount > 0

    def append_message(
        self,
        session_id: str,
        role: str,
        content: str,
        agent: str = "",
        model: str = "",
        elapsed_s: float = 0.0,
        steps: Optional[List[Dict[str, Any]]] = None,
    ) -> int:
        now = time.time()
        steps_str = json.dumps(steps or [], ensure_ascii=False)
        with self._lock:
            with self._connect() as conn:
                cur = conn.execute(
                    """
                    INSERT INTO messages (session_id, role, content, agent, model, elapsed_s, steps_json, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (session_id, role, content, agent, model, float(elapsed_s or 0.0), steps_str, now),
                )
                msg_id = cur.lastrowid

                # Auto-título na primeira mensagem do usuário
                if role == "user":
                    row = conn.execute("SELECT title FROM sessions WHERE id = ?", (session_id,)).fetchone()
                    if row and row["title"] in {"Nova conversa", ""}:
                        auto_t = " ".join(content.strip().split())
                        if len(auto_t) > 48:
                            auto_t = auto_t[:45].rstrip() + "..."
                        conn.execute(
                            "UPDATE sessions SET title = ?, updated_at = ? WHERE id = ?",
                            (auto_t or "Nova conversa", now, session_id),
                        )
                    else:
                        conn.execute("UPDATE sessions SET updated_at = ? WHERE id = ?", (now, session_id))
                else:
                    conn.execute("UPDATE sessions SET updated_at = ? WHERE id = ?", (now, session_id))

                conn.commit()
                return int(msg_id)

    def get_llm_history(self, session_id: str, system_prompt: str, max_messages: int = 20) -> List[Dict[str, str]]:
        sess = self.get_session(session_id)
        msgs = (sess or {}).get("messages", [])
        tail = msgs[-max_messages:]
        out = [{"role": "system", "content": system_prompt}]
        for m in tail:
            if m["role"] in {"user", "assistant"}:
                out.append({"role": m["role"], "content": m["content"]})
        return out


chat_store = ChatStore()
