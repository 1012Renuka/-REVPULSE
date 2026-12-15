"""
Decision Intelligence Agent: Evaluates recovery probability and selects strategy.
"""

class DecisionIntelligenceAgent:
    # Base probabilities by failure reason
    BASE_PROBABILITIES = {
        'insufficient_funds': 0.75,
        'card_declined': 0.20,
        'bank_timeout': 0.90,
        'authentication_failed': 0.60,
        'upi_timeout': 0.70
    }
    
    # Amount-based adjustments
    AMOUNT_THRESHOLDS = {
        'low': 500,      # < 500: auto-retry
        'medium': 2000,  # 500-2000: auto with caution
        'high': 5000     # > 2000: human approval
    }
    
    def evaluate(self, diagnosis):
        """
        Input: diagnosis dict from FailureDiagnosisAgent
        Output: decision dict with action, probability, approval requirement
        """
        failure_reason = diagnosis['failure_reason']
        amount = diagnosis['amount']
        
        # Base probability
        base_prob = self.BASE_PROBABILITIES.get(failure_reason, 0.5)
        
        # Amount-based adjustment
        if amount > self.AMOUNT_THRESHOLDS['high']:
            base_prob *= 0.8  # High value = more conservative
        elif amount < self.AMOUNT_THRESHOLDS['low']:
            base_prob *= 1.1  # Low value = more aggressive
        
        # Cap at 0.95
        recovery_probability = min(base_prob, 0.95)
        
        # Determine action
        action = self._select_action(failure_reason, recovery_probability)
        
        # Determine if human approval needed
        requires_human = (
            amount > self.AMOUNT_THRESHOLDS['high'] and 
            recovery_probability < 0.5
        )
        
        return {
            'recovery_probability': recovery_probability,
            'recommended_action': action,
            'requires_human_approval': requires_human,
            'retry_delay_hours': diagnosis['recommended_delay_hours'],
            'severity': diagnosis['severity'],
            'customer_intent': diagnosis['customer_intent']
        }
    
    def _select_action(self, failure_reason, probability):
        """Select best recovery action based on failure reason and probability"""
        action_map = {
            'insufficient_funds': 'Auto-retry in 24 hours',
            'card_declined': 'Suggest alternate payment method (UPI/Netbanking)',
            'bank_timeout': 'Send immediate new payment link',
            'authentication_failed': 'Send SMS with 3D Secure instructions',
            'upi_timeout': 'Send immediate new payment link'
        }
        return action_map.get(failure_reason, 'Manual Review')