import os
from datetime import timezone, timedelta
from dotenv import load_dotenv

load_dotenv()

# ─── API Keys ────────────────────────────────────────────
NOTION_API_KEY = os.getenv("NOTION_API_KEY")
NOTION_DATABASE_ID = os.getenv("NOTION_DATABASE_ID")
CLAUDE_API_KEY = os.getenv("CLAUDE_API_KEY")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# ─── Constants ───────────────────────────────────────────
NOTION_VERSION = "2022-06-28"
KST = timezone(timedelta(hours=9))
CLAUDE_MODEL = "claude-sonnet-4-20250514"
