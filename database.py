import sqlite3

DB_NAME = "exam_tracker.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db():
    with get_connection() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS courses (
                course_id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_code TEXT NOT NULL UNIQUE,
                course_name TEXT NOT NULL,
                exam_date TEXT NOT NULL,
                target_grade REAL
            );

            CREATE TABLE IF NOT EXISTS topics (
                topic_id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_id INTEGER NOT NULL,
                topic_name TEXT NOT NULL,
                confidence_level INTEGER DEFAULT 1 CHECK(confidence_level BETWEEN 1 AND 5),
                is_completed INTEGER DEFAULT 0 CHECK(is_completed IN (0, 1)),
                FOREIGN KEY (course_id) REFERENCES courses(course_id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS study_sessions (
                session_id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_id INTEGER NOT NULL,
                topic_id INTEGER,
                duration_minutes INTEGER NOT NULL,
                practice_score REAL,
                session_date TEXT NOT NULL,
                notes TEXT,
                FOREIGN KEY (course_id) REFERENCES courses(course_id) ON DELETE CASCADE,
                FOREIGN KEY (topic_id) REFERENCES topics(topic_id) ON DELETE SET NULL
            );
        """)


# --- Courses ---
def add_course(course_code, course_name, exam_date, target_grade=None):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO courses (course_code, course_name, exam_date, target_grade) VALUES (?, ?, ?, ?)",
            (course_code.strip().upper(), course_name.strip(), exam_date, target_grade),
        )


def get_courses():
    with get_connection() as conn:
        return conn.execute("SELECT * FROM courses ORDER BY exam_date ASC").fetchall()


# --- Topics ---
def add_topic(course_id, topic_name, confidence_level=1):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO topics (course_id, topic_name, confidence_level) VALUES (?, ?, ?)",
            (course_id, topic_name.strip(), confidence_level),
        )


def get_topics(course_id):
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM topics WHERE course_id = ? ORDER BY topic_id ASC",
            (course_id,),
        ).fetchall()


# --- Study Sessions ---
def add_session(course_id, topic_id, duration_minutes, session_date, practice_score=None, notes=""):
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO study_sessions
               (course_id, topic_id, duration_minutes, practice_score, session_date, notes)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (course_id, topic_id, duration_minutes, practice_score, session_date, notes.strip()),
        )


def get_sessions(course_id=None):
    with get_connection() as conn:
        if course_id:
            return conn.execute(
                "SELECT * FROM study_sessions WHERE course_id = ? ORDER BY session_date DESC",
                (course_id,),
            ).fetchall()
        return conn.execute("SELECT * FROM study_sessions ORDER BY session_date DESC").fetchall()


if __name__ == "__main__":
    init_db()
    print("Database initialized successfully!")