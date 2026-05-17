from db import execute, fetch_one


def login(username: str, password: str):
  row = fetch_one(
    "SELECT id, username, password, role FROM users WHERE username=?",
    (username,)
  )
  if row is None:
    return None
  if row["password"] != password:
    return None
  return {"id": row["id"], "username": row["username"], "role": row["role"]}


def ensure_default_teacher(username: str, password: str):
  row = fetch_one("SELECT id FROM users WHERE username=?", (username,))
  if row is None:
    execute("INSERT INTO users(username,password,role) VALUES(?,?,?)", (username, password, "teacher"))

