# TASKS — Instagram Follower Monitor

This document defines the step-by-step implementation tasks for the project.

The coding agent must complete the tasks **in order**.

Each task should produce working code before moving to the next task.



--------------------------------------------------
Task 1 — Create Project Structure
--------------------------------------------------

Create the full project directory structure.

Required structure:

ig_follower_monitor/

    crawler/
        ig_crawler.py

    database/
        db.py

    notifier/
        line_notify.py

    config/
        settings.py

    main.py

    requirements.txt
    Dockerfile
    .env.example

    README.md
    ARCHITECTURE.md

Do not implement logic yet.

Only create files and folders.



--------------------------------------------------
Task 2 — Implement Configuration Loader
--------------------------------------------------

File:
config/settings.py

Responsibilities:

Load environment variables using python-dotenv.

Variables:

IG_USERNAME
IG_PASSWORD
TARGET_ACCOUNT
LINE_NOTIFY_TOKEN
CHROME_DRIVER_PATH

Create a configuration class or variables that other modules can import.



--------------------------------------------------
Task 3 — Implement Database Module
--------------------------------------------------

File:
database/db.py

Responsibilities:

Initialize SQLite database.

Database file:

followers.db

Create table if not exists:

followers(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    first_seen DATETIME DEFAULT CURRENT_TIMESTAMP
)

Functions to implement:

init_db()

insert_follower(username)

follower_exists(username)

get_total_followers()



--------------------------------------------------
Task 4 — Implement LINE Notification Module
--------------------------------------------------

File:
notifier/line_notify.py

Responsibilities:

Send notifications using LINE Notify API.

Endpoint:

https://notify-api.line.me/api/notify

Method:

POST

Headers:

Authorization: Bearer {LINE_NOTIFY_TOKEN}

Function:

send_line_notification(message: str)

The function should send a text message.



--------------------------------------------------
Task 5 — Implement Instagram Login
--------------------------------------------------

File:
crawler/ig_crawler.py

Implement Selenium setup.

Responsibilities:

Launch Chrome driver
Open Instagram login page
Login using username and password

Functions:

create_driver()

login_instagram(driver)



--------------------------------------------------
Task 6 — Implement Followers Popup Navigation
--------------------------------------------------

File:
crawler/ig_crawler.py

Add functionality to:

Navigate to

https://www.instagram.com/{TARGET_ACCOUNT}/

Click the followers link.

Open the followers popup.



--------------------------------------------------
Task 7 — Implement Followers Lazy Loading
--------------------------------------------------

File:
crawler/ig_crawler.py

Implement scrolling of the followers popup container.

Instagram followers use lazy loading.

The crawler must:

Scroll the popup container multiple times.

Collect usernames.

Stop scrolling when:

100 usernames have been collected.



--------------------------------------------------
Task 8 — Extract Followers
--------------------------------------------------

File:
crawler/ig_crawler.py

Implement function:

get_latest_followers()

This function must:

login
open followers popup
scroll followers container
extract usernames

Return:

list[str]

Followers must be ordered newest first.



--------------------------------------------------
Task 9 — Implement New Follower Detection
--------------------------------------------------

File:
main.py

Workflow:

1 initialize database
2 run crawler
3 fetch latest followers
4 compare with database

Logic:

for user in followers:

    if follower_exists(user):
        break

    insert_follower(user)
    new_followers.append(user)



--------------------------------------------------
Task 10 — Implement Notification Trigger
--------------------------------------------------

File:
main.py

If new_followers is not empty:

send LINE notification.

Message format:

New Instagram Followers:

user1
user2
user3



--------------------------------------------------
Task 11 — Add Logging
--------------------------------------------------

Add logging across the system.

Log events:

service start

login success

followers fetched

new followers detected

notification sent

errors



--------------------------------------------------
Task 12 — Create requirements.txt
--------------------------------------------------

requirements.txt must include:

selenium
requests
python-dotenv



--------------------------------------------------
Task 13 — Create Dockerfile
--------------------------------------------------

Dockerfile must:

Use base image:

python:3.11-slim

Install:

Google Chrome
ChromeDriver

Install Python dependencies.

Run:

python main.py



--------------------------------------------------
Task 14 — Write README.md
--------------------------------------------------

README must include:

Project overview

Installation steps

Environment variables

Running locally

Docker usage

Deployment to Google Cloud Run

Cloud Scheduler configuration



--------------------------------------------------
Task 15 — Write ARCHITECTURE.md
--------------------------------------------------

ARCHITECTURE.md must explain:

Crawler workflow

Database comparison logic

Notification workflow

Cloud Run + Cloud Scheduler architecture

Include architecture diagrams.



--------------------------------------------------
END OF TASK LIST
--------------------------------------------------