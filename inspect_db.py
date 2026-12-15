import sqlite3

conn = sqlite3.connect('data/recovery_agent.db')
cursor = conn.cursor()

# List all tables
tables = cursor.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
print("=" * 60)
print("DATABASE SCHEMA")
print("=" * 60)
print(f"Tables found: {[t[0] for t in tables]}")

for (table_name,) in tables:
    print(f"\n--- {table_name} ---")
    columns = cursor.execute(f"PRAGMA table_info({table_name})").fetchall()
    for col in columns:
        # col = (cid, name, type, notnull, default_value, pk)
        print(f"  {col[1]:<25} {col[2]:<15} {'PK' if col[5] else ''}")
    
    # Row count
    count = cursor.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
    print(f"  → {count} rows")

# Sample rows
print("\n" + "=" * 60)
print("SAMPLE DATA")
print("=" * 60)
for (table_name,) in tables:
    print(f"\n--- {table_name} (first 3 rows) ---")
    rows = cursor.execute(f"SELECT * FROM {table_name} LIMIT 3").fetchall()
    cols = [c[1] for c in cursor.execute(f"PRAGMA table_info({table_name})").fetchall()]
    print(f"  Columns: {cols}")
    for r in rows:
        print(f"  {r}")

conn.close()