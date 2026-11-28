import os
import time
from datetime import date

import psycopg2
from psycopg2.extras import RealDictCursor
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

DB_HOST = os.getenv("DB_HOST", "db")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "attendance")
DB_USER = os.getenv("DB_USER", "attendance_user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "attendance_pass")

app = FastAPI(title="Attendance Tracker", version="1.0")


def get_conn():
    return psycopg2.connect(
        host=DB_HOST, port=DB_PORT, dbname=DB_NAME,
        user=DB_USER, password=DB_PASSWORD,
        cursor_factory=RealDictCursor,
    )


def init_db():
    for attempt in range(30):
        try:
            conn = get_conn()
            with conn, conn.cursor() as cur:
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS students (
                        id SERIAL PRIMARY KEY,
                        full_name TEXT NOT NULL UNIQUE
                    );""")
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS lessons (
                        id SERIAL PRIMARY KEY,
                        subject TEXT NOT NULL,
                        lesson_date DATE NOT NULL
                    );""")
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS attendance (
                        id SERIAL PRIMARY KEY,
                        student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
                        lesson_id INTEGER NOT NULL REFERENCES lessons(id) ON DELETE CASCADE,
                        present BOOLEAN NOT NULL DEFAULT TRUE,
                        UNIQUE (student_id, lesson_id)
                    );""")
            conn.close()
            print("DB initialized")
            return
        except Exception as e:
            print(f"DB not ready ({attempt+1}/30): {e}")
            time.sleep(2)
    raise RuntimeError("Could not connect to database")


@app.on_event("startup")
def on_startup():
    init_db()


class StudentIn(BaseModel):
    full_name: str


class LessonIn(BaseModel):
    subject: str
    lesson_date: date


class AttendanceIn(BaseModel):
    student_id: int
    lesson_id: int
    present: bool = True


@app.get("/health")
def health():
    try:
        conn = get_conn(); conn.close()
        return {"status": "ok"}
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))


@app.post("/students")
def add_student(payload: StudentIn):
    conn = get_conn()
    try:
        with conn, conn.cursor() as cur:
            cur.execute("INSERT INTO students (full_name) VALUES (%s) RETURNING id;",
                        (payload.full_name,))
            return cur.fetchone()
    finally:
        conn.close()


@app.get("/students")
def list_students():
    conn = get_conn()
    try:
        with conn, conn.cursor() as cur:
            cur.execute("SELECT id, full_name FROM students ORDER BY id;")
            return cur.fetchall()
    finally:
        conn.close()


@app.post("/lessons")
def add_lesson(payload: LessonIn):
    conn = get_conn()
    try:
        with conn, conn.cursor() as cur:
            cur.execute("INSERT INTO lessons (subject, lesson_date) VALUES (%s, %s) RETURNING id;",
                        (payload.subject, payload.lesson_date))
            return cur.fetchone()
    finally:
        conn.close()


@app.get("/lessons")
def list_lessons():
    conn = get_conn()
    try:
        with conn, conn.cursor() as cur:
            cur.execute("SELECT id, subject, lesson_date FROM lessons ORDER BY lesson_date;")
            return cur.fetchall()
    finally:
        conn.close()


@app.post("/attendance")
def mark_attendance(payload: AttendanceIn):
    conn = get_conn()
    try:
        with conn, conn.cursor() as cur:
            cur.execute("""
                INSERT INTO attendance (student_id, lesson_id, present)
                VALUES (%s, %s, %s)
                ON CONFLICT (student_id, lesson_id)
                DO UPDATE SET present = EXCLUDED.present
                RETURNING id;""",
                (payload.student_id, payload.lesson_id, payload.present))
            return cur.fetchone()
    finally:
        conn.close()


@app.get("/students/{student_id}/percent")
def student_percent(student_id: int):
    conn = get_conn()
    try:
        with conn, conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS total, "
                        "SUM(CASE WHEN present THEN 1 ELSE 0 END) AS visited "
                        "FROM attendance WHERE student_id = %s;", (student_id,))
            row = cur.fetchone()
            total = row["total"] or 0
            visited = row["visited"] or 0
            percent = round((visited / total) * 100, 2) if total else 0.0
            return {"student_id": student_id, "total": total,
                    "visited": visited, "percent": percent}
    finally:
        conn.close()


@app.get("/lessons/{lesson_id}/attendance")
def lesson_attendance(lesson_id: int):
    conn = get_conn()
    try:
        with conn, conn.cursor() as cur:
            cur.execute("""
                SELECT s.id AS student_id, s.full_name, a.present
                FROM students s
                LEFT JOIN attendance a
                  ON a.student_id = s.id AND a.lesson_id = %s
                ORDER BY s.id;""", (lesson_id,))
            return cur.fetchall()
    finally:
        conn.close()