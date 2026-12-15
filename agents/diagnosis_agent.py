"""
Database schema migration for RevPulse enhancements.
Adds new tables without breaking existing ones.
"""
import sqlite3

def migrate():
    conn = sqlite3.connect('data/recovery_agent.db')
    cursor = conn.cursor()
    
    # Check if tables exist before creating
    existing_tables = [t[0] for t in cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    ).fetchall()]
    
    migrations = {
        'retry_attempts': """
            CREATE TABLE IF NOT EXISTS retry_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                payment_id TEXT,
                attempt_number INTEGER,
                scheduled_at TIMESTAMP,
                executed_at TIMESTAMP,
                status TEXT,
                reason TEXT,
                FOREIGN KEY (payment_id) REFERENCES payments(razorpay_payment_id)
            )
        """,
        'customer_profiles': """
            CREATE TABLE IF NOT EXISTS customer_profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_email TEXT UNIQUE,
                total_attempts INTEGER DEFAULT 0,
                successful_payments INTEGER DEFAULT 0,
                failed_payments INTEGER DEFAULT 0,
                preferred_method TEXT,
                avg_recovery_probability REAL DEFAULT 0.5,
                last_active TIMESTAMP
            )
        """,
        'revenue_forecasts': """
            CREATE TABLE IF NOT EXISTS revenue_forecasts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                forecast_date DATE,
                predicted_recovery_rate REAL,
                actual_recovery_rate REAL,
                total_at_risk REAL,
                recovered_amount REAL,
                ai_saved_amount REAL
            )
        """,
        'webhook_events': """
            CREATE TABLE IF NOT EXISTS webhook_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_id TEXT UNIQUE,
                signature TEXT,
                payload TEXT,
                received_at TIMESTAMP,
                processed BOOLEAN DEFAULT 0
            )
        """,
        'agent_logs': """
            CREATE TABLE IF NOT EXISTS agent_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_name TEXT,
                payment_id TEXT,
                input_data TEXT,
                output_data TEXT,
                execution_time_ms REAL,
                timestamp TIMESTAMP
            )
        """
    }
    
    for table_name, sql in migrations.items():
        if table_name not in existing_tables:
            cursor.execute(sql)
            print(f"✅ Created table: {table_name}")
        else:
            print(f"⏭️  Table exists: {table_name}")
    
    conn.commit()
    conn.close()
    print("\n✅ Schema migration complete!")

if __name__ == "__main__":
    migrate()