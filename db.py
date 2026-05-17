import os
import sqlite3
from contextlib import contextmanager

DB_PATH = os.path.join(os.path.dirname(__file__), "school.db")

SCHEMA_SQL = r"""
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  username TEXT UNIQUE NOT NULL,
  password TEXT NOT NULL,
  role TEXT NOT NULL CHECK(role IN ('admin','teacher')),
  created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS classes (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  level TEXT NOT NULL CHECK(level IN ('nursery','primary','secondary')),
  name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS teachers (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  full_name TEXT NOT NULL,
  phone TEXT,
  email TEXT
);

CREATE TABLE IF NOT EXISTS subjects (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS teaching_assignments (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  teacher_id INTEGER NOT NULL,
  class_id INTEGER NOT NULL,
  subject_id INTEGER NOT NULL,
  UNIQUE(teacher_id, class_id, subject_id),
  FOREIGN KEY(teacher_id) REFERENCES teachers(id) ON DELETE CASCADE,
  FOREIGN KEY(class_id) REFERENCES classes(id) ON DELETE CASCADE,
  FOREIGN KEY(subject_id) REFERENCES subjects(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS students (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  student_code TEXT UNIQUE,
  full_name TEXT NOT NULL,
  gender TEXT CHECK(gender IN ('male','female')),
  phone TEXT,
  dob TEXT,
  address TEXT
);

CREATE TABLE IF NOT EXISTS enrollments (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  student_id INTEGER NOT NULL,
  class_id INTEGER NOT NULL,
  enrolled_at TEXT DEFAULT CURRENT_TIMESTAMP,
  UNIQUE(student_id, class_id),
  FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE,
  FOREIGN KEY(class_id) REFERENCES classes(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS attendance (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  class_id INTEGER NOT NULL,
  attendance_date TEXT NOT NULL,
  status TEXT NOT NULL CHECK(status IN ('present','absent','late')),
  student_id INTEGER NOT NULL,
  marked_at TEXT DEFAULT CURRENT_TIMESTAMP,
  UNIQUE(class_id, attendance_date, student_id),
  FOREIGN KEY(class_id) REFERENCES classes(id) ON DELETE CASCADE,
  FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS terms (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL UNIQUE,
  start_date TEXT,
  end_date TEXT
);

CREATE TABLE IF NOT EXISTS marks (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  student_id INTEGER NOT NULL,
  class_id INTEGER NOT NULL,
  teacher_id INTEGER,
  subject_id INTEGER NOT NULL,
  term_id INTEGER NOT NULL,
  exam_name TEXT NOT NULL,
  score REAL NOT NULL,
  grade_letter TEXT,
  marked_at TEXT DEFAULT CURRENT_TIMESTAMP,
  UNIQUE(student_id, subject_id, term_id, exam_name),
  FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE,
  FOREIGN KEY(class_id) REFERENCES classes(id) ON DELETE CASCADE,
  FOREIGN KEY(teacher_id) REFERENCES teachers(id) ON DELETE SET NULL,
  FOREIGN KEY(subject_id) REFERENCES subjects(id) ON DELETE CASCADE,
  FOREIGN KEY(term_id) REFERENCES terms(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS timetable_slots (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  class_id INTEGER NOT NULL,
  weekday TEXT NOT NULL CHECK(weekday IN ('mon','tue','wed','thu','fri','sat','sun')),
  slot_time TEXT NOT NULL,
  subject_id INTEGER NOT NULL,
  teacher_id INTEGER,
  UNIQUE(class_id, weekday, slot_time, subject_id),
  FOREIGN KEY(class_id) REFERENCES classes(id) ON DELETE CASCADE,
  FOREIGN KEY(subject_id) REFERENCES subjects(id) ON DELETE CASCADE,
  FOREIGN KEY(teacher_id) REFERENCES teachers(id) ON DELETE SET NULL
);
"""

@contextmanager
def get_conn():
  conn = sqlite3.connect(DB_PATH)
  conn.row_factory = sqlite3.Row
  try:
    yield conn
    conn.commit()
  except:
    conn.rollback()
    raise
  finally:
    conn.close()


def init_db():
  os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
  with get_conn() as conn:
    conn.executescript(SCHEMA_SQL)


def seed_admin_if_missing(default_username="admin", default_password="admin"):
  with get_conn() as conn:
    cur = conn.execute("SELECT id FROM users WHERE username=?", (default_username,))
    row = cur.fetchone()
    if row is None:
      conn.execute(
        "INSERT INTO users(username,password,role) VALUES(?,?,?)",
        (default_username, default_password, "admin")
      )


def fetch_one(query, params=()):
  with get_conn() as conn:
    cur = conn.execute(query, params)
    return cur.fetchone()


def fetch_all(query, params=()):
  with get_conn() as conn:
    cur = conn.execute(query, params)
    return cur.fetchall()


def execute(query, params=()):
  with get_conn() as conn:
    cur = conn.execute(query, params)
    return cur.lastrowid

