"""Application settings loaded from environment variables."""

from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    """Container for runtime configuration."""

    ig_username: str = os.getenv("IG_USERNAME", "")
    ig_password: str = os.getenv("IG_PASSWORD", "")
    target_account: str = os.getenv("TARGET_ACCOUNT", "")
    line_notify_token: str = os.getenv("LINE_NOTIFY_TOKEN", "")
    chrome_driver_path: str = os.getenv("CHROME_DRIVER_PATH", "")
    ig_headless: bool = os.getenv("IG_HEADLESS", "true").lower() in {
        "1",
        "true",
        "yes",
        "y",
    }
    ig_manual_login_timeout: int = int(os.getenv("IG_MANUAL_LOGIN_TIMEOUT", "180"))


settings = Settings()
