"""
Customer Communication Agent: Generates personalized messages.
"""

class CustomerCommunicationAgent:
    TEMPLATES = {
        'insufficient_funds': {
            'sms': "Hi {name}, your payment of Rs {amount} was declined due to insufficient balance. No worries — tap here to retry when ready: {link}",
            'email': "Dear {name},\n\nYour recent payment of Rs {amount} could not be processed due to insufficient funds.\n\nYou can retry your payment using this secure link: {link}\n\nThank you."
        },
        'card_declined': {
            'sms': "Hi {name}, your card was declined for Rs {amount}. Try UPI or Netbanking instead: {link}",
            'email': "Dear {name},\n\nYour card payment of Rs {amount} was declined.\n\nWe recommend trying an alternative payment method like UPI or Netbanking: {link}\n\nThank you."
        },
        'bank_timeout': {
            'sms': "Hi {name}, your bank timed out while processing Rs {amount}. Retry instantly: {link}",
            'email': "Dear {name},\n\nYour payment of Rs {amount} timed out due to a bank-side issue.\n\nYou can complete your payment here: {link}\n\nThank you."
        },
        'authentication_failed': {
            'sms': "Hi {name}, 3D Secure verification failed for Rs {amount}. Complete it here: {link}",
            'email': "Dear {name},\n\nYour payment of Rs {amount} failed during 3D Secure verification.\n\nPlease complete the verification here: {link}\n\nThank you."
        },
        'upi_timeout': {
            'sms': "Hi {name}, your UPI request timed out for Rs {amount}. Try again: {link}",
            'email': "Dear {name},\n\nYour UPI payment of Rs {amount} timed out.\n\nYou can retry here: {link}\n\nThank you."
        }
    }
    
    def generate_message(self, failure_reason, customer_email, amount, link=None):
        """
        Generate personalized recovery message
        """
        name = customer_email.split('@')[0].title()
        template = self.TEMPLATES.get(failure_reason, self.TEMPLATES['insufficient_funds'])
        
        message = template['sms'].format(
            name=name,
            amount=amount,
            link=link or "<payment link>"
        )
        
        return {
            'sms': message,
            'email': template['email'].format(name=name, amount=amount, link=link or "<payment link>"),
            'channel_recommendation': 'sms' if amount < 1000 else 'email'
        }