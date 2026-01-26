"""
Task Queue Manager for Claude Mobile
Handles SQLite database for task queueing and tracking
"""

import sqlite3
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional


class TaskStatus(Enum):
    """Task status enumeration"""

    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class TaskQueue:
    """Manages task queue in SQLite database"""

    def __init__(self, db_path: str):
        """Initialize task queue with database path"""
        self.db_path = db_path
        self._init_database()

    def _init_database(self):
        """Create database tables if they don't exist"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email_id TEXT UNIQUE NOT NULL,
                    subject TEXT NOT NULL,
                    prompt TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    started_at TEXT,
                    completed_at TEXT,
                    result TEXT,
                    error TEXT,
                    reply_to TEXT NOT NULL
                )
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_status
                ON tasks(status)
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_created
                ON tasks(created_at)
            """)
            conn.commit()

    def add_task(self, email_id: str, subject: str, prompt: str, reply_to: str) -> int:
        """
        Add a new task to the queue

        Args:
            email_id: Unique email message ID
            subject: Email subject
            prompt: Task prompt for Claude
            reply_to: Email address to reply to

        Returns:
            Task ID
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """
                INSERT INTO tasks (email_id, subject, prompt, status, created_at, reply_to)
                VALUES (?, ?, ?, ?, ?, ?)
            """,
                (
                    email_id,
                    subject,
                    prompt,
                    TaskStatus.QUEUED.value,
                    datetime.utcnow().isoformat(),
                    reply_to,
                ),
            )
            conn.commit()
            return cursor.lastrowid

    def get_next_task(self) -> Optional[Dict]:
        """
        Get the next queued task

        Returns:
            Task dict or None if no tasks queued
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(
                """
                SELECT * FROM tasks
                WHERE status = ?
                ORDER BY created_at ASC
                LIMIT 1
            """,
                (TaskStatus.QUEUED.value,),
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    def start_task(self, task_id: int):
        """Mark task as running"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                UPDATE tasks
                SET status = ?, started_at = ?
                WHERE id = ?
            """,
                (TaskStatus.RUNNING.value, datetime.utcnow().isoformat(), task_id),
            )
            conn.commit()

    def complete_task(self, task_id: int, result: str):
        """Mark task as completed with result"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                UPDATE tasks
                SET status = ?, completed_at = ?, result = ?
                WHERE id = ?
            """,
                (TaskStatus.COMPLETED.value, datetime.utcnow().isoformat(), result, task_id),
            )
            conn.commit()

    def fail_task(self, task_id: int, error: str):
        """Mark task as failed with error message"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                UPDATE tasks
                SET status = ?, completed_at = ?, error = ?
                WHERE id = ?
            """,
                (TaskStatus.FAILED.value, datetime.utcnow().isoformat(), error, task_id),
            )
            conn.commit()

    def get_task(self, task_id: int) -> Optional[Dict]:
        """Get task by ID"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_all_tasks(self, status: Optional[TaskStatus] = None, limit: int = 100) -> List[Dict]:
        """
        Get all tasks, optionally filtered by status

        Args:
            status: Filter by task status
            limit: Maximum number of tasks to return

        Returns:
            List of task dicts
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            if status:
                cursor = conn.execute(
                    """
                    SELECT * FROM tasks
                    WHERE status = ?
                    ORDER BY created_at DESC
                    LIMIT ?
                """,
                    (status.value, limit),
                )
            else:
                cursor = conn.execute(
                    """
                    SELECT * FROM tasks
                    ORDER BY created_at DESC
                    LIMIT ?
                """,
                    (limit,),
                )
            return [dict(row) for row in cursor.fetchall()]

    def has_running_task(self) -> bool:
        """Check if there's a currently running task"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """
                SELECT COUNT(*) FROM tasks WHERE status = ?
            """,
                (TaskStatus.RUNNING.value,),
            )
            return cursor.fetchone()[0] > 0

    def get_queue_size(self) -> int:
        """Get number of queued tasks"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """
                SELECT COUNT(*) FROM tasks WHERE status = ?
            """,
                (TaskStatus.QUEUED.value,),
            )
            return cursor.fetchone()[0]

    def email_already_processed(self, email_id: str) -> bool:
        """Check if email has already been processed"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """
                SELECT COUNT(*) FROM tasks WHERE email_id = ?
            """,
                (email_id,),
            )
            return cursor.fetchone()[0] > 0
