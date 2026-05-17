from datetime import date

from db import execute, fetch_all, fetch_one


def create_class(level: str, name: str):
  return execute("INSERT INTO classes(level,name) VALUES(?,?)", (level, name))


def list_classes():
  return fetch_all("SELECT id, level, name FROM classes ORDER BY level, name")


def create_student(student_code, full_name, gender=None, phone=None, dob=None, address=None):
  return execute(
    """INSERT INTO students(student_code,full_name,gender,phone,dob,address)
       VALUES(?,?,?,?,?,?)""",
    (student_code, full_name, gender, phone, dob, address)
  )


def list_students(class_id=None):
  if class_id is None:
    return fetch_all("SELECT id, student_code, full_name, gender, phone FROM students ORDER BY full_name")
  return fetch_all(
    """
    SELECT s.id, s.student_code, s.full_name, s.gender, s.phone
    FROM students s
    JOIN enrollments e ON e.student_id = s.id
    WHERE e.class_id=?
    ORDER BY s.full_name
    """,
    (class_id,)
  )


def enroll_student(student_id: int, class_id: int):
  return execute("INSERT INTO enrollments(student_id,class_id) VALUES(?,?)", (student_id, class_id))


def create_teacher(full_name, phone=None, email=None):
  return execute("INSERT INTO teachers(full_name,phone,email) VALUES(?,?,?)", (full_name, phone, email))


def list_teachers():
  return fetch_all("SELECT id, full_name, phone, email FROM teachers ORDER BY full_name")


def create_subject(name: str):
  return execute("INSERT INTO subjects(name) VALUES(?)", (name,))


def list_subjects():
  return fetch_all("SELECT id, name FROM subjects ORDER BY name")


def assign_teacher_to_subject(teacher_id: int, class_id: int, subject_id: int):
  return execute(
    "INSERT INTO teaching_assignments(teacher_id,class_id,subject_id) VALUES(?,?,?)",
    (teacher_id, class_id, subject_id)
  )


def create_term(name: str, start_date=None, end_date=None):
  return execute(
    "INSERT INTO terms(name,start_date,end_date) VALUES(?,?,?)",
    (name, start_date, end_date)
  )


def list_terms():
  return fetch_all("SELECT id, name, start_date, end_date FROM terms ORDER BY name")


def mark_attendance(class_id: int, attendance_date: str, student_id: int, status: str):
  return execute(
    """
    INSERT INTO attendance(class_id,attendance_date,status,student_id)
    VALUES(?,?,?,?)
    """,
    (class_id, attendance_date, status, student_id)
  )


def attendance_summary(class_id: int, attendance_date: str):
  return fetch_all(
    """
    SELECT status, COUNT(*) as total
    FROM attendance
    WHERE class_id=? AND attendance_date=?
    GROUP BY status
    """,
    (class_id, attendance_date)
  )


def list_attendance(class_id: int, attendance_date: str):
  return fetch_all(
    """
    SELECT s.full_name, s.student_code, a.status
    FROM attendance a
    JOIN students s ON s.id=a.student_id
    WHERE a.class_id=? AND a.attendance_date=?
    ORDER BY s.full_name
    """,
    (class_id, attendance_date)
  )


def grade_letter(score: float):
  # Simple grading bands; adjust later if needed
  if score >= 90:
    return "A"
  if score >= 80:
    return "B"
  if score >= 70:
    return "C"
  if score >= 60:
    return "D"
  return "E"


def record_mark(student_id: int, class_id: int, teacher_id: int, subject_id: int, term_id: int, exam_name: str, score: float):
  gl = grade_letter(score)
  return execute(
    """
    INSERT INTO marks(student_id,class_id,teacher_id,subject_id,term_id,exam_name,score,grade_letter)
    VALUES(?,?,?,?,?,?,?,?)
    """,
    (student_id, class_id, teacher_id, subject_id, term_id, exam_name, score, gl)
  )


def student_transcript(student_id: int):
  return fetch_all(
    """
    SELECT
      c.level,
      c.name AS class_name,
      s.full_name,
      sub.name AS subject,
      t.name AS term,
      m.exam_name,
      m.score,
      m.grade_letter
    FROM marks m
    JOIN students s ON s.id=m.student_id
    JOIN classes c ON c.id=m.class_id
    JOIN subjects sub ON sub.id=m.subject_id
    JOIN terms t ON t.id=m.term_id
    WHERE m.student_id=?
    ORDER BY c.level, c.name, t.name, sub.name
    """,
    (student_id,)
  )


def timetable_add(class_id: int, weekday: str, slot_time: str, subject_id: int, teacher_id: int | None):
  return execute(
    """
    INSERT INTO timetable_slots(class_id,weekday,slot_time,subject_id,teacher_id)
    VALUES(?,?,?,?,?)
    """,
    (class_id, weekday, slot_time, subject_id, teacher_id)
  )


def timetable_for_class(class_id: int):
  return fetch_all(
    """
    SELECT ts.weekday, ts.slot_time, sub.name AS subject, COALESCE(t.full_name,'') AS teacher
    FROM timetable_slots ts
    JOIN subjects sub ON sub.id=ts.subject_id
    LEFT JOIN teachers t ON t.id=ts.teacher_id
    WHERE ts.class_id=?
    ORDER BY ts.weekday, ts.slot_time
    """,
    (class_id,)
  )

