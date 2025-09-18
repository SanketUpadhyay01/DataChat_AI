"""
DataChat AI - Session Management Service
YASH Technologies - Intelligent Data Analytics Platform
"""
import sqlite3
import uuid
import re
import logging
from datetime import datetime
from typing import Dict, List, Optional

from core.config import settings

logger = logging.getLogger(__name__)


class SessionManager:
    """Session management for chat history with SQLite backend."""

    def __init__(self, db_path: str = None):
        self.db_path = db_path or settings.SESSION_DB_PATH
        self._init_db()
        logger.info(f"SessionManager initialized with database: {self.db_path}")

    def _init_db(self):
        """Initialize SQLite database for session management."""
        logger.info("Initializing session database")
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                session_name TEXT DEFAULT 'New Conversation'
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                message_type TEXT,
                content TEXT,
                sql_query TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (session_id) REFERENCES sessions (session_id)
            )
        """)

        conn.commit()
        conn.close()
        logger.debug("Session database initialized successfully")
    
    def create_session(self) -> str:
        """Create a new chat session."""
        session_id = str(uuid.uuid4())
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO sessions (session_id, session_name) VALUES (?, ?)",
            (session_id, f"Chat {datetime.now().strftime('%m/%d %H:%M')}")
        )

        conn.commit()
        conn.close()
        logger.info(f"New session created: {session_id}")
        return session_id
    
    def update_session_name(self, session_id: str, first_user_question: str):
        """Update session name based on first user question."""
        # Truncate question to reasonable length and clean it
        clean_question = re.sub(r'[^\w\s-]', '', first_user_question)
        session_name = clean_question[:50] + "..." if len(clean_question) > 50 else clean_question

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            "UPDATE sessions SET session_name = ? WHERE session_id = ?",
            (session_name, session_id)
        )

        conn.commit()
        conn.close()
        logger.info(f"Session {session_id} renamed to: {session_name}")

    def delete_session(self, session_id: str):
        """Delete a chat session and its messages."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("DELETE FROM messages WHERE session_id = ?", (session_id,))
        cursor.execute("DELETE FROM sessions WHERE session_id = ?", (session_id,))

        conn.commit()
        conn.close()
        logger.info(f"Session deleted: {session_id}")

    def save_message(self, session_id: str, message_type: str, content: str, sql_query: str = None):
        """Save a message to the session."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO messages (session_id, message_type, content, sql_query) 
            VALUES (?, ?, ?, ?)
        """, (session_id, message_type, content, sql_query))

        cursor.execute(
            "UPDATE sessions SET last_activity = CURRENT_TIMESTAMP WHERE session_id = ?",
            (session_id,)
        )

        conn.commit()
        conn.close()
        logger.debug(f"Message saved for session {session_id}: {message_type}")

    def get_session_history(self, session_id: str) -> List[Dict]:
        """Get chat history for a session."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT message_type, content, sql_query, timestamp 
            FROM messages 
            WHERE session_id = ? 
            ORDER BY timestamp ASC
        """, (session_id,))

        history = []
        for row in cursor.fetchall():
            history.append({
                'type': row[0],
                'content': row[1],
                'sql_query': row[2],
                'timestamp': row[3]
            })

        conn.close()
        logger.debug(f"Retrieved {len(history)} messages for session {session_id}")
        return history

    def get_all_sessions(self) -> List[Dict]:
        """Get all chat sessions."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT session_id, session_name, created_at, last_activity 
            FROM sessions 
            ORDER BY last_activity DESC
        """)

        sessions = []
        for row in cursor.fetchall():
            sessions.append({
                'session_id': row[0],
                'name': row[1],
                'created_at': row[2],
                'last_activity': row[3]
            })

        conn.close()
        logger.debug(f"Retrieved {len(sessions)} sessions")
        return sessions

    def session_exists(self, session_id: str) -> bool:
        """Check if a session exists."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("SELECT 1 FROM sessions WHERE session_id = ?", (session_id,))
        exists = cursor.fetchone() is not None

        conn.close()
        return exists

    def get_session_info(self, session_id: str) -> Optional[Dict]:
        """Get session information."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT session_id, session_name, created_at, last_activity 
            FROM sessions 
            WHERE session_id = ?
        """, (session_id,))

        row = cursor.fetchone()
        conn.close()

        if row:
            return {
                'session_id': row[0],
                'name': row[1],
                'created_at': row[2],
                'last_activity': row[3]
            }
        return None

    def cleanup_old_sessions(self, days_old: int = 30):
        """Clean up sessions older than specified days."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            DELETE FROM messages 
            WHERE session_id IN (
                SELECT session_id FROM sessions 
                WHERE julianday('now') - julianday(last_activity) > ?
            )
        """, (days_old,))

        cursor.execute("""
            DELETE FROM sessions 
            WHERE julianday('now') - julianday(last_activity) > ?
        """, (days_old,))

        deleted_count = cursor.rowcount
        conn.commit()
        conn.close()
        
        logger.info(f"Cleaned up {deleted_count} old sessions (older than {days_old} days)")
        return deleted_count

    def get_session_statistics(self) -> Dict:
        """Get session statistics."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Total sessions
        cursor.execute("SELECT COUNT(*) FROM sessions")
        total_sessions = cursor.fetchone()[0]

        # Total messages
        cursor.execute("SELECT COUNT(*) FROM messages")
        total_messages = cursor.fetchone()[0]

        # Active sessions (activity in last 7 days)
        cursor.execute("""
            SELECT COUNT(*) FROM sessions 
            WHERE julianday('now') - julianday(last_activity) <= 7
        """)
        active_sessions = cursor.fetchone()[0]

        # Average messages per session
        cursor.execute("""
            SELECT AVG(message_count) FROM (
                SELECT COUNT(*) as message_count 
                FROM messages 
                GROUP BY session_id
            )
        """)
        avg_messages = cursor.fetchone()[0] or 0

        conn.close()

        return {
            'total_sessions': total_sessions,
            'total_messages': total_messages,
            'active_sessions': active_sessions,
            'average_messages_per_session': round(avg_messages, 2)
        }