"""
database.py — SQLite by default (zero setup needed).
Switch to MySQL by setting USE_MYSQL = True and filling in credentials.
"""

import sqlite3
import json
from datetime import datetime

# ─── Config ───────────────────────────────────────────────────────────────────
USE_MYSQL   = False   # Set True to use MySQL instead
SQLITE_PATH = "fitness.db"

# MySQL credentials (only used if USE_MYSQL = True)
MYSQL_CONFIG = {
    "host":     "localhost",
    "user":     "root",
    "password": "yourpassword",
    "database": "fitness_db"
}

# ─── SQLite helpers ───────────────────────────────────────────────────────────

def get_sqlite_connection():
    conn = sqlite3.connect(SQLITE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_sqlite():
    conn = get_sqlite_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS recommendations (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT,
            age         INTEGER,
            weight      REAL,
            height      REAL,
            gender      TEXT,
            activity    TEXT,
            goal        TEXT,
            bmi         REAL,
            tdee        INTEGER,
            plan_type   TEXT,
            result_json TEXT,
            created_at  TEXT
        )
    """)
    conn.commit()
    conn.close()

# ─── MySQL helpers ────────────────────────────────────────────────────────────

def get_mysql_connection():
    try:
        import mysql.connector # type: ignore
        return mysql.connector.connect(**MYSQL_CONFIG)
    except ImportError:
        raise RuntimeError("mysql-connector-python not installed. Run: pip install mysql-connector-python")

def init_mysql():
    conn = get_mysql_connection()
    cursor = conn.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {MYSQL_CONFIG['database']}")
    cursor.execute(f"USE {MYSQL_CONFIG['database']}")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS recommendations (
            id          INT AUTO_INCREMENT PRIMARY KEY,
            name        VARCHAR(100),
            age         INT,
            weight      FLOAT,
            height      FLOAT,
            gender      VARCHAR(10),
            activity    VARCHAR(50),
            goal        VARCHAR(50),
            bmi         FLOAT,
            tdee        INT,
            plan_type   VARCHAR(50),
            result_json TEXT,
            created_at  VARCHAR(30)
        )
    """)
    conn.commit()
    cursor.close()
    conn.close()

# ─── Public API ───────────────────────────────────────────────────────────────

def init_db():
    if USE_MYSQL:
        init_mysql()
    else:
        init_sqlite()

def save_recommendation(user_data, result):
    init_db()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    values = (
        user_data.get("name", ""),
        int(user_data.get("age", 0)),
        float(user_data.get("weight", 0)),
        float(user_data.get("height", 0)),
        user_data.get("gender", ""),
        user_data.get("activity", ""),
        user_data.get("goal", ""),
        result["stats"]["bmi"],
        result["stats"]["tdee"],
        result["plan_type"],
        json.dumps(result),
        now
    )

    if USE_MYSQL:
        conn = get_mysql_connection()
        cursor = conn.cursor()
        cursor.execute(f"USE {MYSQL_CONFIG['database']}")
        cursor.execute("""
            INSERT INTO recommendations
            (name,age,weight,height,gender,activity,goal,bmi,tdee,plan_type,result_json,created_at)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, values)
        conn.commit()
        cursor.close()
        conn.close()
    else:
        conn = get_sqlite_connection()
        conn.execute("""
            INSERT INTO recommendations
            (name,age,weight,height,gender,activity,goal,bmi,tdee,plan_type,result_json,created_at)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
        """, values)
        conn.commit()
        conn.close()

def get_all_recommendations():
    init_db()
    if USE_MYSQL:
        conn   = get_mysql_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(f"USE {MYSQL_CONFIG['database']}")
        cursor.execute("SELECT * FROM recommendations ORDER BY id DESC LIMIT 50")
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
    else:
        conn   = get_sqlite_connection()
        cursor = conn.execute("SELECT * FROM recommendations ORDER BY id DESC LIMIT 50")
        rows   = [dict(r) for r in cursor.fetchall()]
        conn.close()

    # Parse result_json back to dict
    for r in rows:
        try:
            r["result"] = json.loads(r.get("result_json", "{}"))
            del r["result_json"]
        except Exception:
            pass
    return rows
