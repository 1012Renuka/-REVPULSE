import sqlite3

conn = sqlite3.connect('data/recovery_agent.db')
cur = conn.cursor()

   # 1) Put all failed payments back into 'Analyzed' so Recovery + Outreach have work to do
cur.execute("UPDATE payments SET recovery_status='Analyzed' WHERE status='failed'")

   # 2) Reset the audit log action fields so the queue looks fresh
cur.execute("UPDATE audit_log SET action_taken='Pending review', result='Awaiting action'")

   # 3) Flag high-value + low-confidence cases for the Escalation Queue (human-in-the-loop demo)
cur.execute("""
       UPDATE audit_log SET escalated=1
       WHERE payment_id IN (
           SELECT a.payment_id FROM audit_log a
           JOIN payments p ON a.payment_id = p.razorpay_payment_id
           WHERE p.amount > 2000 AND a.recovery_probability < 0.6
       )
   """)
conn.commit()

   # Fallback: if none matched, escalate the 2 lowest-confidence high-value rows
if cur.execute("SELECT COUNT(*) FROM audit_log WHERE escalated=1").fetchone()[0] == 0:
       cur.execute("""
           UPDATE audit_log SET escalated=1 WHERE id IN (
               SELECT a.id FROM audit_log a
               JOIN payments p ON a.payment_id = p.razorpay_payment_id
               ORDER BY a.recovery_probability ASC LIMIT 2
           )
       """)
       conn.commit()

print("✅ Demo data reset!")
print("   - Failed payments back to 'Analyzed'")
print("   - Escalation queue populated")
conn.close()