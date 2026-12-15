import sqlite3
import hashlib
import hmac
import json
from datetime import datetime

class SecurityEngine:
    def __init__(self, db_path='data/recovery_agent.db'):
        self.db_path = db_path
        self._ensure_schema()

    def _ensure_schema(self):
        """Add hash columns to audit_log if they don't exist."""
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        cols = [info[1] for info in cur.execute("PRAGMA table_info(audit_log)").fetchall()]
        if 'prev_hash' not in cols:
            cur.execute("ALTER TABLE audit_log ADD COLUMN prev_hash TEXT")
            cur.execute("ALTER TABLE audit_log ADD COLUMN current_hash TEXT")
            conn.commit()
        conn.close()

    def seal_chain(self):
        """Compute and store hashes for the entire audit log to create a chain."""
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        rows = cur.execute("SELECT id, payment_id, action_taken, timestamp FROM audit_log ORDER BY id").fetchall()
        
        prev_hash = "GENESIS"
        for row in rows:
            row_id, pid, action, ts = row
            data_str = f"{row_id}:{pid}:{action}:{ts}:{prev_hash}"
            current_hash = hashlib.sha256(data_str.encode()).hexdigest()
            cur.execute("UPDATE audit_log SET prev_hash=?, current_hash=? WHERE id=?", (prev_hash, current_hash, row_id))
            prev_hash = current_hash
            
        conn.commit()
        conn.close()
        return True

    def verify_chain(self):
        """Check if the hash chain is intact."""
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        rows = cur.execute("SELECT id, payment_id, action_taken, timestamp, prev_hash, current_hash FROM audit_log ORDER BY id").fetchall()
        conn.close()

        if not rows:
            return {'valid': True, 'message': 'Log is empty.'}

        expected_prev = "GENESIS"
        for row in rows:
            row_id, pid, action, ts, stored_prev, stored_curr = row
            if stored_prev is None or stored_curr is None:
                return {'valid': False, 'message': f'Row {row_id} is not sealed.'}
            
            data_str = f"{row_id}:{pid}:{action}:{ts}:{expected_prev}"
            computed_hash = hashlib.sha256(data_str.encode()).hexdigest()
            
            if computed_hash != stored_curr:
                return {'valid': False, 'message': f'Tamper detected at Row {row_id}! Hash mismatch.'}
            
            expected_prev = stored_curr
            
        return {'valid': True, 'message': f'Chain valid. {len(rows)} blocks verified.'}

    def verify_webhook_signature(self, payload, signature, secret):
        """Verify Razorpay webhook signature using HMAC-SHA256."""
        try:
            expected_signature = hmac.new(
                secret.encode(), 
                payload.encode(), 
                hashlib.sha256
            ).hexdigest()
            
            is_valid = hmac.compare_digest(expected_signature, signature)
            return {'valid': is_valid, 'message': 'Signature matches.' if is_valid else 'Signature mismatch!'}
        except Exception as e:
            return {'valid': False, 'message': str(e)}

    def check_idempotency(self, event_id):
        """Check if we already processed this event. Uses the existing webhook_events schema."""
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()
        
        # Check if event already exists (query only event_id — faster than SELECT *)
        existing = cur.execute(
            "SELECT event_id FROM webhook_events WHERE event_id=?", (event_id,)
        ).fetchone()
        
        if existing:
            conn.close()
            return {'processed': True, 'message': f'Event {event_id} already processed. Skipped (idempotent).'}
        
        # Insert into the existing 6-column schema: (id, event_id, signature, payload, received_at, processed)
        # id is AUTOINCREMENT so we skip it; processed=1 means "handled"
        cur.execute(
            "INSERT INTO webhook_events (event_id, signature, payload, received_at, processed) "
            "VALUES (?, ?, ?, ?, 1)",
            (event_id, 'n/a', 'n/a', datetime.now().isoformat())
        )
        conn.commit()
        conn.close()
        return {'processed': False, 'message': 'New event. Processing...'}