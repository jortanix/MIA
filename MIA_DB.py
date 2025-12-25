import sqlite3
from pathlib import Path
from datetime import date, datetime, timedelta

DB_PATH = Path("mia.db")


def get_conn():
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = get_conn()
    cur = conn.cursor()

    # Table des tâches
    cur.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT NOT NULL,
            due_date TEXT,
            status TEXT NOT NULL DEFAULT 'todo',
            points INTEGER NOT NULL DEFAULT 10
        )
    """)

    # Table utilisateur avec points et streak
    cur.execute("""
        CREATE TABLE IF NOT EXISTS user (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            name TEXT NOT NULL,
            total_points INTEGER NOT NULL DEFAULT 0,
            current_streak INTEGER NOT NULL DEFAULT 0,
            last_active_date TEXT
        )
    """)

    # Utilisateur unique
    cur.execute("""
        INSERT OR IGNORE INTO user (id, name, total_points, current_streak, last_active_date)
        VALUES (1, 'Laura', 0, 0, NULL)
    """)

    conn.commit()
    conn.close()


# ---------- Gestion des tâches ----------

def add_task(description, due_date=None, points=10):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO tasks(description, due_date, status, points) VALUES (?, ?, 'todo', ?)",
        (description, due_date, points),
    )
    conn.commit()
    conn.close()


def list_tasks():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, description, due_date, status, points FROM tasks ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()
    return rows


def complete_task(task_id: int):
    """Marque une tâche comme terminée, ajoute les points et met à jour le streak."""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT points, status FROM tasks WHERE id = ?", (task_id,))
    row = cur.fetchone()
    if row is None:
        conn.close()
        return False
    pts, status = row
    if status == "done":
        conn.close()
        return False

    cur.execute("UPDATE tasks SET status = 'done' WHERE id = ?", (task_id,))
    cur.execute("UPDATE user SET total_points = total_points + ? WHERE id = 1", (pts,))
    conn.commit()
    conn.close()

    mark_active_today()
    return True


def skip_task(task_id: int, cost_multiplier: int = 2):
    """Permet de 'payer' en points pour éviter une tâche (status = skipped)."""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT points, status FROM tasks WHERE id = ?", (task_id,))
    row = cur.fetchone()
    if row is None:
        conn.close()
        return False, "not_found"
    pts, status = row
    if status in ("done", "skipped"):
        conn.close()
        return False, "already_done"

    cost = pts * cost_multiplier

    cur.execute("SELECT total_points FROM user WHERE id = 1")
    user_row = cur.fetchone()
    if user_row is None:
        conn.close()
        return False, "no_user"
    total_points = user_row[0]

    if total_points < cost:
        conn.close()
        return False, "not_enough_points"

    cur.execute("UPDATE user SET total_points = total_points - ? WHERE id = 1", (cost,))
    cur.execute("UPDATE tasks SET status = 'skipped' WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()
    return True, cost


# ---------- Stats utilisateur / streak ----------

def get_user_stats():
    """Renvoie (name, total_points, current_streak) pour l’utilisateur."""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT name, total_points, current_streak FROM user WHERE id = 1")
    row = cur.fetchone()
    conn.close()
    return row


def mark_active_today(bonus_per_day: int = 5):
    """
    Marque aujourd'hui comme jour actif (tâche terminée ou Pomodoro fini),
    met à jour le streak et donne un petit bonus de points.
    """
    today = date.today().isoformat()
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT current_streak, last_active_date FROM user WHERE id = 1")
    row = cur.fetchone()
    if row is None:
        conn.close()
        return
    current_streak, last_active = row

    if last_active == today:
        conn.close()
        return  # déjà compté aujourd’hui

    # Calcul du nouveau streak
    if last_active is None:
        new_streak = 1
    else:
        last = datetime.fromisoformat(last_active).date()
        if last == date.today() - timedelta(days=1):
            new_streak = current_streak + 1
        else:
            new_streak = 1

    cur.execute("""
        UPDATE user
        SET current_streak = ?, last_active_date = ?, total_points = total_points + ?
        WHERE id = 1
    """, (new_streak, today, bonus_per_day))
    conn.commit()
    conn.close()