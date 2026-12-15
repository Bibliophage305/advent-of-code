import os
from datetime import datetime

from dotenv import load_dotenv

load_dotenv()

YEAR = int(os.getenv("YEAR", datetime.now().year))
MAX_DAYS = 25 if YEAR < 2025 else 12
TOKEN = os.getenv("TOKEN")
