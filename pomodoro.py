import threading
import time
from MIA_DB import get_conn, mark_active_today

class PomodoroManager:
    def __init__(self, callback_start=None, callback_end=None):
        self.thread = None
        self.running = False
        self.callback_start = callback_start
        self.callback_end = callback_end
        self.focus_minutes = 25
        self.reward_points = 20

    def start_pomodoro(self):
        if self.running:
            return False
        self.running = True
        self.thread = threading.Thread(target=self._run_pomodoro, daemon=True)
        self.thread.start()
        if self.callback_start:
            self.callback_start(self.focus_minutes)
        return True

    def _run_pomodoro(self):
        time.sleep(self.focus_minutes * 60)
        if not self.running:
            return
        # Ajouter les points de focus
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("UPDATE user SET total_points = total_points + ? WHERE id = 1", (self.reward_points,))
        conn.commit()
        conn.close()

        # Marquer le jour actif pour le streak
        mark_active_today()

        if self.callback_end:
            self.callback_end(self.reward_points)
        self.running = False

    def cancel_pomodoro(self):
        if not self.running:
            return False
        self.running = False
        return True

    def is_running(self):
        return self.running
