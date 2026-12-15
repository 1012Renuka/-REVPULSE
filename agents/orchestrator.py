"""
Orchestrator Agent: Coordinates the complete recovery workflow.
"""
import sqlite3
from datetime import datetime
from .failure_diagnosis import FailureDiagnosisAgent
from .decision_intelligence import DecisionIntelligenceAgent
from .recovery_execution import RecoveryExecutionAgent
from .learning_agent import LearningAgent
class OrchestratorAgent:
    def __init__(self, db_path='data/recovery_agent.db'):
        self.db_path = db_path
        self.diagnosis_agent = FailureDiagnosisAgent()
        self.decision_agent = DecisionIntelligenceAgent()
        self.execution_agent = RecoveryExecutionAgent()
        self.learning_agent = LearningAgent()
    
    def process_failed_payment(self, payment_id):
        """
        Complete workflow: Diagnose → Decide → Execute → Learn
        Returns: dict with all agent outputs
        """
        # Step 1: Get payment data
        conn = sqlite3.connect(self.db_path)
        payment = conn.execute(
            "SELECT * FROM payments WHERE razorpay_payment_id=?", 
            (payment_id,)
        ).fetchone()
        conn.close()
        
        if not payment:
            return {'error': 'Payment not found'}
        
        payment_dict = {
            'payment_id': payment[1],
            'amount': payment[2],
            'failure_reason': payment[5],
            'customer_email': payment[6]
        }
        
        # Step 2: Diagnose
        diagnosis = self.diagnosis_agent.analyze(payment_dict)
        
        # Step 3: Decide
        decision = self.decision_agent.evaluate(diagnosis)
        
        # Step 4: Execute (if approved)
        execution = None
        if decision['requires_human_approval']:
            execution = {'status': 'pending_human_approval'}
        else:
            execution = self.execution_agent.execute(decision)
        
        # Step 5: Learn
        learning = self.learning_agent.record_outcome(payment_id, decision, execution)
        
        return {
            'payment_id': payment_id,
            'diagnosis': diagnosis,
            'decision': decision,
            'execution': execution,
            'learning': learning,
            'timestamp': datetime.now().isoformat()
        }
    
    def batch_process(self, payment_ids):
        """Process multiple payments"""
        results = []
        for pid in payment_ids:
            result = self.process_failed_payment(pid)
            results.append(result)
        return results