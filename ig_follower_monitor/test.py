"""Quick crawler smoke test: print newest five Instagram followers."""

import logging
import sys

from config.settings import settings
from crawler.ig_crawler import get_latest_followers


def main() -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )

    missing = []
    if not settings.ig_username:
        missing.append("IG_USERNAME")
    if not settings.ig_password:
        missing.append("IG_PASSWORD")
    if not settings.target_account:
        missing.append("TARGET_ACCOUNT")

    if missing:
        print("Missing required environment variables:", ", ".join(missing))
        return 1

    print(f"IG_HEADLESS={settings.ig_headless}")
    followers = get_latest_followers()
    if not followers:
        print("No followers fetched. Check credentials, target account, and Chrome/ChromeDriver setup.")
        return 2

    newest_five = followers[:5]
    print("Newest 5 followers:")
    for username in newest_five:
        print(username)

    return 0


if __name__ == "__main__":
    sys.exit(main())
