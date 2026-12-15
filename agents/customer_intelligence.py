import sqlite3
import pandas as pd

class CustomerIntelligenceAgent:
    def __init__(self, db_path='data/recovery_agent.db'):
        self.db_path = db_path

    def analyze_all_customers(self):
        conn = sqlite3.connect(self.db_path)
        payments = pd.read_sql_query("SELECT * FROM payments", conn)
        conn.close()

        if payments.empty:
            return []

        profiles = []
        for email in payments['customer_email'].unique():
            cust_data = payments[payments['customer_email'] == email]
            total = len(cust_data)
            success = len(cust_data[cust_data['status'] == 'captured'])
            failed = len(cust_data[cust_data['status'] == 'failed'])
            success_rate = (success / total) if total > 0 else 0

            failed_data = cust_data[cust_data['status'] == 'failed']
            if not failed_data.empty:
                top_reason = failed_data['failure_reason'].mode()[0]
            else:
                top_reason = 'None'

            if success_rate >= 0.7:
                reliability = 'High'
            elif success_rate >= 0.4:
                reliability = 'Medium'
            else:
                reliability = 'Low'

            profiles.append({
                'email': email,
                'total': total,
                'success': success,
                'failed': failed,
                'success_rate': success_rate,
                'top_failure_reason': top_reason,
                'reliability': reliability
            })
        return profiles