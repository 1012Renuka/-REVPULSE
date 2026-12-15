"""
Recovery Execution Agent: Executes authorized recovery actions.
"""
import sys
import os
# Add the parent directory (project root) to the path so we can import test_link
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import time
from test_link import create_recovery_link

class RecoveryExecutionAgent:
    def execute(self, decision):
        """
        Input: decision dict from DecisionIntelligenceAgent
        Output: execution result dict
        """
        if decision['requires_human_approval']:
            return {
                'status': 'pending_human_approval',
                'message': 'High-value, low-confidence case routed to human queue'
            }
        
        # For now, return success placeholder
        # Actual Razorpay link generation happens in dashboard
        return {
            'status': 'authorized_for_execution',
            'action': decision['recommended_action'],
            'probability': decision['recovery_probability'],
            'retry_delay_hours': decision['retry_delay_hours']
        }
    
    def generate_recovery_link(self, amount, email, payment_id):
        """Generate actual Razorpay payment link"""
        try:
            reference_id = f"{payment_id}_{int(time.time())}"
            url = create_recovery_link(
                amount_inr=amount,
                email=email,
                reference_id=reference_id
            )
            return {
                'status': 'success',
                'url': url,
                'reference_id': reference_id
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }