from rp_client import get_client

def create_recovery_link(amount_inr=499, email="rahul.sharma@example.com", reference_id="ai_recovery_demo"):
    client = get_client()
    link = client.payment_link.create({
        "amount": int(amount_inr * 100),
        "currency": "INR",
        "description": "AI Recovery retry link",
        "customer": {"name": "Rahul Sharma", "email": email, "contact": "9876543210"},
        "notify": {"sms": False, "email": True},
        "reference_id": reference_id
    })
    return link["short_url"]

if __name__ == "__main__":
    print("REAL Razorpay test payment link:")
    print(create_recovery_link())