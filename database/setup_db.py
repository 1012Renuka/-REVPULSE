import sqlite3
import os

def setup_database():
    # Make sure the 'data' folder exists
    os.makedirs('data', exist_ok=True)

    # Path to our database file
    db_path = os.path.join('data', 'recovery_agent.db')

    # Connect (creates the file if it's not there yet)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # TABLE 1: payments  -> stores every payment + its recovery status
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            razorpay_payment_id TEXT UNIQUE,
            amount REAL,
            currency TEXT,
            status TEXT,
            failure_reason TEXT,
            customer_email TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            recovery_status TEXT DEFAULT 'Pending',
            recovery_probability REAL
        )
    ''')

    # TABLE 2: audit_log -> the AI's decision diary (required for the pitch!)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            payment_id TEXT,
            failure_reason TEXT,
            ai_analysis TEXT,
            recovery_probability REAL,
            recommended_action TEXT,
            action_taken TEXT,
            result TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            escalated INTEGER DEFAULT 0
        )
    ''')

    conn.commit()
    conn.close()
    print("✅ Database created successfully at: data/recovery_agent.db")

if __name__ == "__main__":
    setup_database()