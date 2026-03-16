# Instagram Follower Monitor

## Project Overview
`ig_follower_monitor` is a Python service that checks the latest Instagram followers for a target account, compares them with a local SQLite database, and sends LINE notifications when new followers are detected.

## Installation
1. Create a virtual environment.
2. Install dependencies.

```bash
cd ig_follower_monitor
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Environment Variables
Create a `.env` file from `.env.example` and set values:

- `IG_USERNAME`: Instagram login username
- `IG_PASSWORD`: Instagram login password
- `TARGET_ACCOUNT`: Instagram account to monitor
- `LINE_NOTIFY_TOKEN`: LINE Notify token
- `CHROME_DRIVER_PATH`: path to ChromeDriver binary

Example:

```bash
cp .env.example .env
```

## Running Locally
Ensure Chrome + ChromeDriver are installed and compatible.

```bash
python main.py
```

The service runs one cycle and exits.

## Docker Usage
Build and run:

```bash
docker build -t ig-follower-monitor .
docker run --rm --env-file .env ig-follower-monitor
```

## GCP Deployment (Cloud Run)
Build and push image:

```bash
gcloud builds submit --tag gcr.io/<PROJECT_ID>/ig-follower-monitor
```

Deploy to Cloud Run:

```bash
gcloud run deploy ig-follower-monitor \
  --image gcr.io/<PROJECT_ID>/ig-follower-monitor \
  --platform managed \
  --region <REGION> \
  --allow-unauthenticated \
  --set-env-vars IG_USERNAME=<IG_USERNAME>,IG_PASSWORD=<IG_PASSWORD>,TARGET_ACCOUNT=<TARGET_ACCOUNT>,LINE_NOTIFY_TOKEN=<LINE_NOTIFY_TOKEN>,CHROME_DRIVER_PATH=/usr/bin/chromedriver
```

## Cloud Scheduler Setup
Create a scheduler job that triggers Cloud Run every 5 minutes.

```bash
gcloud scheduler jobs create http ig-follower-monitor-job \
  --schedule="*/5 * * * *" \
  --http-method=POST \
  --uri="https://<CLOUD_RUN_URL>" \
  --location=<REGION> \
  --oidc-service-account-email=<SERVICE_ACCOUNT_EMAIL>
```

Use a service account with permission to invoke the Cloud Run service.
