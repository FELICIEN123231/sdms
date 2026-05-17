import os

from auth import login
from db import init_db, seed_admin_if_missing
from services import (
  create_class, list_classes,
  create_student, list_students, enroll_student,
  create_teacher, list_teachers,
  create_subject, list_subjects,
  assign_teacher_to_subject,
  create_term, list_terms,
  mark_attendance, attendance_summary, list_attendance,
  record_mark, student_transcript,
  timetable_add, timetable_for_class
)
from utils import ask, ask_int, ask_float, menu_choice


def print_banner():
  print("="*70)
  print(" SCHOOL DATA MANAGEMENT SYSTEM (Nursery • Primary • Secondary) ")
  print("="*70)


def prompt_login():
  print("\nLogin")
  username = ask("Username: ")
  password = ask("Password: ")
  user = login(username, password)
  if not user:
    print("Invalid username/password")
    return None
  return user


def role_menu(user_role: str):
  while True:
    print("\nMain Menu")
    print("1) Classes")
    print("2) Students")
    print("3) Teachers")
    print("4) Subjects")
    print("5) Assign Teaching (Teacher-Class-Subject)")
    print("6) Terms")
    print("7) Attendance")
    print("8) Marks / Grades")
    print("9) Timetable")
    print("0) Logout")

    c = menu_choice(9) if user_role in ("admin","teacher") else menu_choice(0)
    if c == 0:
      return

    if c == 1:
      manage_classes()
    elif c == 2:
      manage_students(user_role)
    elif c == 3:
      manage_teachers(user_role)
    elif c == 4:
      manage_subjects(user_role)
    elif c == 5:
      manage_assignments(user_role)
    elif c == 6:
      manage_terms(user_role)
    elif c == 7:
      manage_attendance(user_role)
    elif c == 8:
      manage_marks(user_role)
    elif c == 9:
      manage_timetable(user_role)


def manage_classes():
  print("\n== Classes / Grades ==")
  print("1) Add class")
  print("2) List classes")
  c = menu_choice(2)
  if c == 1:
    level = ask("Level (nursery/primary/secondary): ").lower()
    name = ask("Class name (unique): ")
    try:
      create_class(level, name)
      print("Class added.")
    except Exception as e:
      print("Error:", e)
  else:
    rows = list_classes()
    for r in rows:
      print(f"[{r['id']}] {r['level'].upper()} - {r['name']}")


def manage_students(user_role: str):
  print("\n== Students ==")
  print("1) Add student")
  print("2) List students")
  print("3) Enroll student to class")
  c = menu_choice(3)

  if c == 1:
    student_code = ask("Student code (optional but recommended): ")
    full_name = ask("Full name: ")
    gender = ask("Gender (male/female, optional): ").lower() or None
    phone = ask("Phone (optional): ") or None
    dob = ask("DOB YYYY-MM-DD (optional): ") or None
    address = ask("Address (optional): ") or None
    try:
      create_student(student_code or None, full_name, gender, phone, dob, address)
      print("Student added.")
    except Exception as e:
      print("Error:", e)

  elif c == 2:
    class_id_s = ask("Filter by class_id? (blank for all): ", default="")
    class_id = int(class_id_s) if class_id_s else None
    rows = list_students(class_id)
    for r in rows:
      print(f"[{r['id']}] {r['student_code']} - {r['full_name']}")

  elif c == 3:
    if user_role != "admin":
      print("Only admin can enroll students.")
      return
    student_id = ask_int("Student id: ")
    class_id = ask_int("Class id: ")
    try:
      enroll_student(student_id, class_id)
      print("Enrollment saved.")
    except Exception as e:
      print("Error:", e)


def manage_teachers(user_role: str):
  print("\n== Teachers ==")
  print("1) Add teacher")
  print("2) List teachers")
  c = menu_choice(2)
  if c == 1:
    if user_role != "admin":
      print("Only admin can add teachers.")
      return
    full_name = ask("Full name: ")
    phone = ask("Phone (optional): ") or None
    email = ask("Email (optional): ") or None
    try:
      create_teacher(full_name, phone, email)
      print("Teacher added.")
    except Exception as e:
      print("Error:", e)
  else:
    rows = list_teachers()
    for r in rows:
      print(f"[{r['id']}] {r['full_name']}")


def manage_subjects(user_role: str):
  print("\n== Subjects ==")
  print("1) Add subject")
  print("2) List subjects")
  c = menu_choice(2)
  if c == 1:
    if user_role != "admin":
      print("Only admin can add subjects.")
      return
    name = ask("Subject name: ")
    try:
      create_subject(name)
      print("Subject added.")
    except Exception as e:
      print("Error:", e)
  else:
    rows = list_subjects()
    for r in rows:
      print(f"[{r['id']}] {r['name']}")


def manage_assignments(user_role: str):
  print("\n== Teaching Assignments ==")
  if user_role != "admin":
    print("Only admin can assign teaching assignments.")
    return
  teacher_id = ask_int("Teacher id: ")
  class_id = ask_int("Class id: ")
  subject_id = ask_int("Subject id: ")
  try:
    assign_teacher_to_subject(teacher_id, class_id, subject_id)
    print("Assignment saved.")
  except Exception as e:
    print("Error:", e)


def manage_terms(user_role: str):
  print("\n== Terms ==")
  print("1) Add term")
  print("2) List terms")
  c = menu_choice(2)
  if c == 1:
    if user_role != "admin":
      print("Only admin can add terms.")
      return
    name = ask("Term name (e.g., Term 1 / 2026): ")
    start_date = ask("Start date (YYYY-MM-DD, optional): ", default="") or None
    end_date = ask("End date (YYYY-MM-DD, optional): ", default="") or None
    try:
      create_term(name, start_date, end_date)
      print("Term added.")
    except Exception as e:
      print("Error:", e)
  else:
    for r in list_terms():
      print(f"[{r['id']}] {r['name']} ({r['start_date']} - {r['end_date']})")


def manage_attendance(user_role: str):
  print("\n== Attendance ==")
  class_id = ask_int("Class id: ")
  attendance_date = ask("Date (YYYY-MM-DD): ")
  students = list_students(class_id)
  if not students:
    print("No enrolled students for this class.")
    return

  print("Mark attendance for each student")
  if user_role not in ("admin","teacher"):
    print("Not allowed.")
    return

  for s in students:
    status = ask(f"{s['full_name']} ({s['student_code']}) status [present/absent/late]: ").lower().strip()
    if status not in ("present","absent","late"):
      print("Invalid status; set to present.")
      status = "present"
    try:
      mark_attendance(class_id, attendance_date, s["id"], status)
    except Exception as e:
      print("Error saving for", s["full_name"], ":", e)

  print("Saved.")
  summ = attendance_summary(class_id, attendance_date)
  print("Summary:")
  for row in summ:
    print(f"- {row['status']}: {row['total']}")

  view = ask("View attendance list? (y/n): ", default="n").lower()
  if view == 'y':
    for r in list_attendance(class_id, attendance_date):
      print(f"{r['full_name']} -> {r['status']}")


def manage_marks(user_role: str):
  print("\n== Marks / Grades ==")
  if user_role not in ("admin","teacher"):
    print("Not allowed.")
    return

  print("1) Record mark")
  print("2) View student transcript")
  c = menu_choice(2)

  if c == 1:
    student_id = ask_int("Student id: ")
    class_id = ask_int("Class id: ")
    teacher_id_s = ask("Teacher id (optional; press Enter to skip): ", default="")
    teacher_id = int(teacher_id_s) if teacher_id_s else None
    subject_id = ask_int("Subject id: ")
    term_id = ask_int("Term id: ")
    exam_name = ask("Exam name (e.g., Midterm, Exam 1): ")
    score = ask_float("Score (number): ")

    try:
      record_mark(student_id, class_id, teacher_id, subject_id, term_id, exam_name, score)
      print("Mark recorded.")
    except Exception as e:
      print("Error:", e)

  else:
    student_id = ask_int("Student id: ")
    rows = student_transcript(student_id)
    if not rows:
      print("No marks found.")
      return
    for r in rows:
      print(
        f"[{r['level'].upper()}] {r['class_name']} | {r['term']} | {r['subject']} | {r['exam_name']} => {r['score']} ({r['grade_letter']})"
      )


def manage_timetable(user_role: str):
  print("\n== Timetable ==")
  print("1) Add timetable slot")
  print("2) View timetable for class")
  c = menu_choice(2)

  if c == 1:
    if user_role != "admin":
      print("Only admin can manage timetable slots.")
      return
    class_id = ask_int("Class id: ")
    weekday = ask("Weekday (mon,tue,wed,thu,fri,sat,sun): ").lower().strip()
    slot_time = ask("Slot time (e.g., 07:30-08:20): ")
    subject_id = ask_int("Subject id: ")
    teacher_id_s = ask("Teacher id (optional): ", default="")
    teacher_id = int(teacher_id_s) if teacher_id_s else None
    try:
      timetable_add(class_id, weekday, slot_time, subject_id, teacher_id)
      print("Timetable slot saved.")
    except Exception as e:
      print("Error:", e)

  else:
    class_id = ask_int("Class id: ")
    rows = timetable_for_class(class_id)
    if not rows:
      print("No timetable found.")
      return
    for r in rows:
      teacher = r['teacher']
      print(f"{r['weekday'].upper()} {r['slot_time']} -> {r['subject']} (Teacher: {teacher})")


def main():
  print_banner()
  init_db()
  seed_admin_if_missing()

  while True:
    user = prompt_login()
    if not user:
      continue

    print(f"\nLogged in as: {user['username']} ({user['role']})")

    if user['role'] in ('admin','teacher'):
      role_menu(user['role'])

    # back to login after logout
    print("Logged out.")


if __name__ == "__main__":
  main()

