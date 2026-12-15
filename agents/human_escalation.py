"""
Human Escalation Agent: Routes sensitive cases for manual review.
"""
import sqlite3
from datetime import datetime

class HumanEscalationAgent:
    def __init__(self, db_path='data/recovery_agent.db'):
        self.db_path = db_path
    
    def should_escalate(self, decision, payment_data):
        """
        Determine if a case needs human approval
        """
        amount = payment_data.get('amount', 0)
        probability = decision['recovery_probability']
        
        # Escalation rules:
        # 1. High value (> 5000) + low confidence (< 0.5)
        # 2. Repeated failures for same customer
        # 3. Sensitive failure reasons (authentication issues)
        
        if amount > 5000 and probability < 0.5:
            return True, 'High value + low confidence'
        
        if payment_data.get('failure_reason') == 'authentication_failed':
            return True, 'Authentication failure requires human verification'
        
        return False, None
    
    def escalate(self, payment_id, reason):
        """
        Mark a payment for human review in the database
        """
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            "UPDATE audit_log SET escalated=1 WHERE payment_id=?",
            (payment_id,)
        )
        conn.commit()
        conn.close()
        
        return {
            'status': 'escalated',
            'payment_id': payment_id,
            'reason': reason,
            'timestamp': datetime.now().isoformat()
        }