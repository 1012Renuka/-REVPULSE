"""
Failure Diagnosis Agent: Identifies root cause and severity.
"""

class FailureDiagnosisAgent:
    FAILURE_PATTERNS = {
        'insufficient_funds': {
            'severity': 'low',
            'customer_intent': 'high',
            'retry_viable': True,
            'recommended_delay_hours': 24,
            'analysis_template': 'Customer likely has temporary cash flow issue. High chance of success later.'
        },
        'card_declined': {
            'severity': 'medium',
            'customer_intent': 'medium',
            'retry_viable': False,
            'recommended_delay_hours': 0,
            'analysis_template': 'Card might be blocked or expired. Low chance of retry on same card.'
        },
        'bank_timeout': {
            'severity': 'low',
            'customer_intent': 'very_high',
            'retry_viable': True,
            'recommended_delay_hours': 0,
            'analysis_template': 'Technical glitch on bank side. Customer intent to pay is very high.'
        },
        'authentication_failed': {
            'severity': 'medium',
            'customer_intent': 'high',
            'retry_viable': True,
            'recommended_delay_hours': 1,
            'analysis_template': '3D Secure step incomplete. Customer may need guidance.'
        },
        'upi_timeout': {
            'severity': 'low',
            'customer_intent': 'high',
            'retry_viable': True,
            'recommended_delay_hours': 2,
            'analysis_template': 'UPI request timed out. Quick retry likely to succeed.'
        }
    }
    
    def analyze(self, payment_data):
        """
        Input: payment_data dict
        Output: diagnosis dict with severity, intent, retry viability
        """
        failure_reason = payment_data.get('failure_reason', 'unknown')
        pattern = self.FAILURE_PATTERNS.get(failure_reason, {
            'severity': 'unknown',
            'customer_intent': 'unknown',
            'retry_viable': False,
            'recommended_delay_hours': 0,
            'analysis_template': 'Unknown failure pattern. Manual review recommended.'
        })
        
        return {
            'failure_reason': failure_reason,
            'severity': pattern['severity'],
            'customer_intent': pattern['customer_intent'],
            'retry_viable': pattern['retry_viable'],
            'recommended_delay_hours': pattern['recommended_delay_hours'],
            'ai_analysis': pattern['analysis_template'],
            'amount': payment_data.get('amount', 0),
            'customer_email': payment_data.get('customer_email', '')
        }