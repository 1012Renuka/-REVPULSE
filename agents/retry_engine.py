import sqlite3
from datetime import datetime, timedelta

class RetryEngine:
    def __init__(self, db_path='data/recovery_agent.db', max_retries=3):
        self.db_path = db_path
        self.max_retries = max_retries

    def _now(self):
        return datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    def get_attempts(self, payment_id):
        conn = sqlite3.connect(self.db_path)
        rows = conn.execute(
            "SELECT * FROM retry_attempts WHERE payment_id=? ORDER BY id", (payment_id,)
        ).fetchall()
        conn.close()
        return rows

    def schedule_retry(self, payment_id, delay_hours, reason):
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        existing = cur.execute(
            "SELECT COUNT(*) FROM retry_attempts WHERE payment_id=?", (payment_id,)
        ).fetchone()[0]
        if existing >= self.max_retries:
            conn.close()
            return {'status': 'blocked', 'reason': 'max_retries_reached',
                    'message': f'Already {existing} attempts (limit {self.max_retries}). '
                               f'No further retry — avoids repeated unnecessary retries.'}
        pending = cur.execute(
            "SELECT COUNT(*) FROM retry_attempts WHERE payment_id=? AND status='scheduled'",
            (payment_id,)
        ).fetchone()[0]
        if pending >= 1:
            conn.close()
            return {'status': 'blocked', 'reason': 'duplicate_pending',
                    'message': 'A retry is already scheduled for this payment. '
                               'Skipping duplicate (transaction-risk protection).'}
        scheduled_at = (datetime.now() + timedelta(hours=delay_hours)).strftime('%Y-%m-%d %H:%M:%S')
        cur.execute(
            "INSERT INTO retry_attempts (payment_id, attempt_number, scheduled_at, status, reason) "
            "VALUES (?,?,?,?,?)",
            (payment_id, existing + 1, scheduled_at, 'scheduled', reason)
        )
        conn.commit()
        att_id = cur.lastrowid
        conn.close()
        return {'status': 'scheduled', 'attempt_id': att_id, 'attempt_number': existing + 1,
                'scheduled_at': scheduled_at, 'delay_hours': delay_hours, 'reason': reason,
                'message': f'Retry #{existing+1} scheduled for {scheduled_at} (delay {delay_hours}h).'}

    def get_due_retries(self):
        conn = sqlite3.connect(self.db_path)
        rows = conn.execute(
            "SELECT * FROM retry_attempts WHERE status='scheduled' AND scheduled_at <= ? "
            "ORDER BY scheduled_at", (self._now(),)
        ).fetchall()
        conn.close()
        return rows

    def process_due(self):
        due = self.get_due_retries()
        if not due:
            return {'count': 0, 'message': 'No retries are due right now.'}
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        for r in due:
            cur.execute(
                "UPDATE retry_attempts SET status='executed', executed_at=? WHERE id=?",
                (self._now(), r[0])
            )
        conn.commit()
        conn.close()
        return {'count': len(due),
                'message': f'{len(due)} scheduled retry(s) fired (status → executed). '
                           f'In production this triggers the Razorpay recovery-link flow.'}

    def all_attempts(self):
        conn = sqlite3.connect(self.db_path)
        rows = conn.execute("SELECT * FROM retry_attempts ORDER BY id DESC").fetchall()
        conn.close()
        return rows

    def stats(self):
        conn = sqlite3.connect(self.db_path)
        total = conn.execute("SELECT COUNT(*) FROM retry_attempts").fetchone()[0]
        sched = conn.execute("SELECT COUNT(*) FROM retry_attempts WHERE status='scheduled'").fetchone()[0]
        execd = conn.execute("SELECT COUNT(*) FROM retry_attempts WHERE status='executed'").fetchone()[0]
        distinct = conn.execute("SELECT COUNT(DISTINCT payment_id) FROM retry_attempts").fetchone()[0]
        conn.close()
        return {'total': total, 'scheduled': sched, 'executed': execd, 'distinct_payments': distinct}