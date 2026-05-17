# TODO - School Data Management System (Python)

## Step 1: Project scaffolding
- [ ] Create project folder structure
- [ ] Add entrypoint `main.py` with interactive CLI menu

## Step 2: Database layer
- [ ] Create `db.py` (SQLite connection)
- [ ] Create `schema.sql` (tables for users, students, classes/grades, subjects, teachers, enrollments, attendance, marks, timetable)
- [ ] Add `init_db()` to create schema on first run

## Step 3: Auth / roles
- [ ] Implement admin/teacher login (simple username+password, role-based)
- [ ] Seed initial admin on first run

## Step 4: Core services
- [ ] Student management (CRUD, bulk import CSV)
- [ ] Teacher management (CRUD)
- [ ] Class/grade management (nursery/primary/secondary)
- [ ] Subject + teaching assignments
- [ ] Enrollment (student -> class/grade)

## Step 5: Attendance
- [ ] Mark attendance by class/date
- [ ] Attendance summaries per period

## Step 6: Grades / marks
- [ ] Record marks per subject/term/exam
- [ ] Generate transcript / report card

## Step 7: Timetable
- [ ] Manage weekly timetable per class

## Step 8: Reports & exports
- [ ] Export reports to CSV
- [ ] Print reports in terminal (nicely formatted)

## Step 9: UI polish
- [ ] Make “very interesting to all user's interface” via:
  - [ ] Consistent prompts
  - [ ] Color output (optional)
  - [ ] Clear tables (tabulate)
  - [ ] Friendly messages

## Step 10: Testing
- [ ] Run full flow with seed/demo data
- [ ] Verify foreign key constraints and validations

