def ask(prompt, default=None):
  if default is None:
    return input(prompt).strip()
  value = input(f"{prompt} [{default}]: ").strip()
  return value if value else default


def ask_int(prompt, default=None):
  while True:
    s = ask(prompt, default)
    try:
      return int(s)
    except ValueError:
      print("Enter a valid integer.")


def ask_float(prompt, default=None):
  while True:
    s = ask(prompt, default)
    try:
      return float(s)
    except ValueError:
      print("Enter a valid number.")


def menu_choice(max_choice):
  while True:
    c = input("Select option: ").strip()
    try:
      i = int(c)
      if 1 <= i <= max_choice:
        return i
    except ValueError:
      pass
    print(f"Enter a number between 1 and {max_choice}.")

