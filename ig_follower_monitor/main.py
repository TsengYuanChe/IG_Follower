"""Entrypoint for Instagram follower monitor."""

import logging

from crawler.ig_crawler import get_latest_followers
from database.db import follower_exists, init_db, insert_follower
from notifier.line_notify import send_line_notification


def configure_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )


def build_notification_message(new_followers: list[str]) -> str:
    return "New Instagram Followers:\n\n" + "\n".join(new_followers)


def run() -> None:
    logging.info("Service start")
    init_db()

    followers = get_latest_followers()
    if not followers:
        logging.info("No followers fetched; service exit")
        return

    new_followers: list[str] = []

    for username in followers:
        if follower_exists(username):
            break

        if insert_follower(username):
            new_followers.append(username)

    if new_followers:
        logging.info("New followers detected: %d", len(new_followers))
        message = build_notification_message(new_followers)
        sent = send_line_notification(message)
        if sent:
            logging.info("Notification sent")
        else:
            logging.error("Notification failed")
    else:
        logging.info("No new followers detected")


def main() -> None:
    configure_logging()
    try:
        run()
    except Exception:
        logging.exception("Unhandled error")
        raise


if __name__ == "__main__":
    main()
