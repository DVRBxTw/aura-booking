import os
import re
import secrets
from contextlib import closing
from datetime import date
from pathlib import Path

import psycopg2
from dotenv import load_dotenv
from flask import Flask, abort, flash, redirect, render_template, request, session, url_for

load_dotenv()
app = Flask(__name__)
app.config.update(SECRET_KEY=os.environ["SECRET_KEY"], MAX_CONTENT_LENGTH=8192,
                  SESSION_COOKIE_SAMESITE="Lax", SESSION_COOKIE_SECURE=bool(os.getenv("RENDER")))
database = os.environ["DATABASE_URL"]
rooms = ("101", "102", "201", "202", "301", "302")


def connect():
    return psycopg2.connect(database, connect_timeout=8)


@app.cli.command("init-db")
def init_db():
    with closing(connect()) as conn, conn, conn.cursor() as cur:
        cur.execute(Path(__file__).with_name("schema.sql").read_text(encoding="utf-8"))


@app.get("/")
def index():
    session.setdefault("token", secrets.token_hex(24))
    with closing(connect()) as conn, conn.cursor() as cur:
        cur.execute('''SELECT check_in_date, check_out_date, booker_name, booked_rooms
                       FROM "BookOrder" ORDER BY book_id DESC LIMIT 50''')
        return render_template("index.html", data=cur.fetchall(), rooms=rooms)


@app.post("/book")
def book():
    f = request.form
    if not session.get("token") or f.get("token") != session["token"]:
        abort(400)
    try:
        start, end = (date.fromisoformat(f[key]) for key in ("check_in", "check_out"))
        name, phone, room = (f[key].strip() for key in ("name", "phone", "room"))
        if (end <= start or not 1 <= len(name) <= 24 or room not in rooms
                or not re.fullmatch(r"[0-9]{8,15}", phone)):
            raise ValueError
    except (KeyError, ValueError):
        flash("請確認暱稱、房號及電話格式，退房日須晚於入住日。")
        return redirect(url_for("index"), 303)
    with closing(connect()) as conn, conn, conn.cursor() as cur:
        cur.execute("SELECT pg_advisory_xact_lock(%s)", (int(room),))
        cur.execute('''SELECT 1 FROM "BookOrder" WHERE %s = ANY(booked_rooms)
                       AND check_in_date < %s AND check_out_date > %s LIMIT 1''',
                    (room, end, start))
        if cur.fetchone():
            flash("這段期間已有人預訂，請換一間房或調整日期。")
        else:
            cur.execute('''INSERT INTO "BookOrder" (check_in_date, check_out_date,
                           booker_name, booker_phone, booked_rooms) VALUES (%s,%s,%s,%s,%s)''',
                        (start, end, name, phone, [room]))
            flash(f"已新增 {room} 房的示範訂單。")
    return redirect(url_for("index"), 303)
