import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "mock_token")
    TOR_PROXY_URL = os.getenv("TOR_PROXY_URL", "socks5://127.0.0.1:9050")
    ROBOSATS_ONION_URL = os.getenv("ROBOSATS_ONION_URL", "http://mock.onion")
    ROBOT_TOKEN = os.getenv("ROBOT_TOKEN", None)

    def __init__(self):
        if not self.ROBOT_TOKEN:
            import secrets
            self.ROBOT_TOKEN = secrets.token_hex(32)

settings = Settings()
