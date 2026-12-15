import os
from dotenv import load_dotenv
load_dotenv()
print("KEY_ID =", repr(os.getenv("RZP_KEY_ID")))
print("SECRET =", repr(os.getenv("RZP_KEY_SECRET")))