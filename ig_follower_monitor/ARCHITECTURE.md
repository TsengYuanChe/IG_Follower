# Architecture

## Crawler Workflow
1. Load credentials and target account from environment variables.
2. Start Selenium Chrome driver.
3. Log into Instagram.
4. Open target profile and followers popup.
5. Scroll popup container (lazy loading).
6. Extract up to 100 usernames ordered newest to oldest.

## Database Logic
- SQLite file: `followers.db`
- Table: `followers(id, username, first_seen)`
- Processing rule:
  1. Iterate fetched usernames from newest to oldest.
  2. Stop when first existing username is found.
  3. Insert all usernames before that point as new followers.

## Notification Flow
- Build message only when new followers are detected.
- Send message through LINE Notify API:
  - Endpoint: `https://notify-api.line.me/api/notify`
  - Auth: `Authorization: Bearer <LINE_NOTIFY_TOKEN>`

## Cloud Run Architecture
```text
Cloud Scheduler (every 5 min)
        |
        v
Cloud Run service container
        |
        v
Python main.py
  |- crawler/ig_crawler.py (Selenium)
  |- database/db.py (SQLite)
  |- notifier/line_notify.py (LINE API)
        |
        v
LINE notification (if new followers)
```

## Sequence Diagram
```text
Scheduler -> Cloud Run: Trigger HTTP request
Cloud Run -> main.py: Start execution
main.py -> db.py: init_db()
main.py -> ig_crawler.py: get_latest_followers()
ig_crawler.py -> Instagram: login + open followers + scroll + extract
ig_crawler.py -> main.py: followers list
main.py -> db.py: follower_exists() / insert_follower()
main.py -> line_notify.py: send_line_notification(message)
line_notify.py -> LINE Notify API: POST /api/notify
Cloud Run -> Scheduler: Execution complete
```
