import csv
import os

from db import DB_PATH, fetch_all


def export_csv(filename: str, headers: list[str], rows: list[list]):
  out_path = os.path.join(os.path.dirname(__file__), filename)
  with open(out_path, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(headers)
    w.writerows(rows)
  return out_path


def attendance_export(class_id: int, attendance_date: str):
  rows = fetch_all(
    """
    SELECT s.student_code, s.full_name, a.status
    FROM attendance a
    JOIN students s ON s.id=a.student_id
    WHERE a.class_id=? AND a.attendance_date=?
    ORDER BY s.full_name
    """,
    (class_id, attendance_date)
  )
  data = [[r["student_code"], r["full_name"], r["status"]] for r in rows]
  return export_csv(
    f"attendance_{class_id}_{attendance_date}.csv",
    ["student_code","full_name","status"],
    data
  )

