"""LINE Notify integration."""

import logging
import requests

from config.settings import settings

LINE_NOTIFY_ENDPOINT = "https://notify-api.line.me/api/notify"


def send_line_notification(message: str) -> bool:
    """Send a message through LINE Notify API."""
    if not settings.line_notify_token:
        logging.error("LINE_NOTIFY_TOKEN is not set; skipping notification")
        return False

    headers = {"Authorization": f"Bearer {settings.line_notify_token}"}
    payload = {"message": message}

    try:
        response = requests.post(
            LINE_NOTIFY_ENDPOINT,
            headers=headers,
            data=payload,
            timeout=30,
        )
        response.raise_for_status()
        logging.info("LINE notification sent successfully")
        return True
    except requests.RequestException:
        logging.exception("Failed to send LINE notification")
        return False
