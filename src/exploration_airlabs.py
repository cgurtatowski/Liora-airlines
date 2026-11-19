import os
from dotenv import load_dotenv

load_dotenv()
cle = os.getenv("AIRLABS_API_KEY")
print(cle is not None)