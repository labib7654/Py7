import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "7243808108:AAFxlT-1HQ6twyVewzWqgdEgXd0EK_j4o5Y")
ADMIN_ID = int(os.getenv("ADMIN_ID", "7411444902"))
BOT_NAME = os.getenv("BOT_NAME", "متجر فولو زون")
CURRENCY = os.getenv("CURRENCY", "USD")
