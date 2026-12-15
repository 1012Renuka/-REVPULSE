import sqlite3
import pandas as pd
from datetime import datetime

class ForecastEngine:
    def __init__(self, db_path='data/recovery_agent.db'):
        self.db_path = db_path

    def compute(self):
        conn = sqlite3.connect(self.db_path)
        payments = pd.read_sql_query("SELECT * FROM payments", conn)
        conn.close()

        failed = payments[payments['status'] == 'failed']
        total_failed_value = float(failed['amount'].sum())

        predicted_recoverable = float((failed['amount'] * failed['recovery_probability']).sum())
        predicted_rate = (predicted_recoverable / total_failed_value * 100) if total_failed_value > 0 else 0

        confirmed = payments[(payments['status'] == 'captured') &
                             (payments['recovery_status'].isin(['Link Generated']))]
        confirmed_recovered = float(confirmed['amount'].sum())

        at_risk_now = total_failed_value - confirmed_recovered
        high_conf = failed[failed['recovery_probability'] >= 0.7]
        high_conf_value = float(high_conf['amount'].sum())

        return {
            'total_failed_value': total_failed_value,
            'predicted_recoverable': predicted_recoverable,
            'predicted_rate': predicted_rate,
            'confirmed_recovered': confirmed_recovered,
            'at_risk_now': at_risk_now,
            'high_conf_value': high_conf_value,
            'failed_count': len(failed),
            'high_conf_count': len(high_conf),
        }

    def log_snapshot(self):
        f = self.compute()
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            "INSERT INTO revenue_forecasts (forecast_date, predicted_recovery_rate, "
            "actual_recovery_rate, total_at_risk, recovered_amount, ai_saved_amount) "
            "VALUES (?,?,?,?,?,?)",
            (datetime.now().strftime('%Y-%m-%d'), f['predicted_rate'],
             (f['confirmed_recovered']/f['total_failed_value']*100) if f['total_failed_value'] else 0,
             f['at_risk_now'], f['confirmed_recovered'], f['confirmed_recovered'])
        )
        conn.commit()
        conn.close()

    def history(self):
        conn = sqlite3.connect(self.db_path)
        h = pd.read_sql_query("SELECT * FROM revenue_forecasts ORDER BY forecast_date", conn)
        conn.close()
        return h