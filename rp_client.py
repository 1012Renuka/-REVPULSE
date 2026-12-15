import os
from dotenv import load_dotenv
import razorpay

load_dotenv()

def get_client():
    key_id = os.getenv("RZP_KEY_ID")
    key_secret = os.getenv("RZP_KEY_SECRET")
    if not key_id or not key_secret:
        raise Exception("Keys not found. Check your .env file.")
    return razorpay.Client(auth=(key_id, key_secret))