import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = Path(__file__).with_name("progress.db")

TABLES = """
CREATE TABLE IF NOT EXISTS quiz_attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    activity TEXT NOT NULL,
    topic TEXT NOT NULL,
    correct_answers INTEGER NOT NULL,
    total_questions INTEGER NOT NULL,
    score_percentage INTEGER NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);
CREATE TABLE IF NOT EXISTS question_attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    attempt_id INTEGER NOT NULL REFERENCES quiz_attempts(id),
    question TEXT NOT NULL,
    student_answer TEXT NOT NULL,
    correct_answer TEXT NOT NULL,
    is_correct INTEGER NOT NULL,
    explanation TEXT
);
"""


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(TABLES)  # creates the tables the first time
    return conn


def save_attempt(topic, questions, answers, activity="Quiz"):
    correct = sum(a == q["answer"] for q, a in zip(questions, answers))
    total = len(questions)
    with closing(connect()) as conn, conn:  # commit, then close
        attempt_id = conn.execute(
            "INSERT INTO quiz_attempts (activity, topic, correct_answers,"
            " total_questions, score_percentage) VALUES (?, ?, ?, ?, ?)",
            (activity, topic, correct, total, round(100 * correct / total)),
        ).lastrowid
        conn.executemany(
            "INSERT INTO question_attempts (attempt_id, question, student_answer,"
            " correct_answer, is_correct, explanation) VALUES (?, ?, ?, ?, ?, ?)",
            [(attempt_id, q["question"], a, q["answer"], a == q["answer"],
              q["explanation"]) for q, a in zip(questions, answers)],
        )
    return attempt_id


def get_attempts():
    """All attempts, oldest first, as a list of dicts."""
    with closing(connect()) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM quiz_attempts ORDER BY id").fetchall()
    return [dict(r) for r in rows]


def get_mistakes(limit=8):
    """Latest wrong answers, newest first."""
    with closing(connect()) as conn:
        return conn.execute(
            "SELECT question, student_answer, correct_answer FROM question_attempts"
            " WHERE is_correct = 0 ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
