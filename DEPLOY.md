# Deploy

From your laptop to a URL your Fire TV can open. Two hosts are covered: **Google Cloud Run** (scales to zero, a free monthly allowance) and **Fly.io** (simple, a few dollars a month at most). Both give you HTTPS.

Before you deploy anything public, read [LEGAL.md](LEGAL.md). A URL anyone can open is publishing; turn on TV auth (`AUTH_MODE=token` or `pair`) so only your TVs can read it.

## 1. Run locally

```bash
cd backend
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt            # + -r requirements-yfinance.txt if you use yfinance
cp .env.example .env                       # fill only what you use; .env is git-ignored
set -a && . ./.env && set +a
uvicorn terminal_backend.main:app --host 0.0.0.0 --port 8000
```

Open `http://localhost:8000/`. With an empty `.env`, every panel shows sample data. Switch panels to real providers with `SOURCES` (see [backend/README.md](backend/README.md)). Fire TV on the same Wi-Fi: open `http://<your-computer-ip>:8000/` in Silk to try it before you deploy.

Same thing in Docker:

```bash
docker build -t tv-terminal .                                   # --build-arg WITH_YFINANCE=true to include yfinance
docker run --rm -p 8000:8080 --env-file backend/.env tv-terminal
```

## 2a. Google Cloud Run

**Cost.** Cloud Run bills per use. With request-based billing, the free allowance is 180,000 vCPU-seconds, 360,000 GiB-seconds and 2 million requests a month, per billing account (check the Cloud Run pricing page for current numbers). One TV polling during market hours is roughly 100,000–150,000 short requests a month, mostly cache hits, so it normally stays inside the free allowance. With **min instances 0** the service sleeps when nobody asks, and quiet hours (below) let it sleep all night. You need a billing account on file. Cloud Build and Artifact Registry, used for the build, have small free allowances; expect cents at most.

1. Install the gcloud CLI, then:
   ```bash
   gcloud auth login
   gcloud config set project YOUR_PROJECT_ID
   gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com secretmanager.googleapis.com
   ```
2. Put secrets in Secret Manager (only the ones you use):
   ```bash
   printf '%s' "$(openssl rand -hex 32)" | gcloud secrets create tv-secret-key --data-file=-
   printf '%s' 'your-admin-password'      | gcloud secrets create tv-admin-password --data-file=-
   printf '%s' 'your-fred-key'            | gcloud secrets create tv-fred-key --data-file=-
   ```
   Give the Cloud Run runtime service account the "Secret Manager Secret Accessor" role on them (the console offers this on first deploy).
3. Deploy from the repo root (Cloud Build uses the Dockerfile):
   ```bash
   gcloud run deploy tv-terminal --source . --region us-east1 \
     --allow-unauthenticated --min-instances 0 --max-instances 1 \
     --memory 512Mi --cpu 1 \
     --set-env-vars "^@^AUTH_MODE=pair@SOURCES=yieldCurve=fred,ratesFx=fred,calendarWeek=fred,calendarToday=fred,news=rss@RSS_FEEDS=Federal Reserve|https://www.federalreserve.gov/feeds/press_all.xml" \
     --set-secrets "SECRET_KEY=tv-secret-key:latest,ADMIN_PASSWORD=tv-admin-password:latest,FRED_API_KEY=tv-fred-key:latest"
   ```
   `--allow-unauthenticated` lets the TV reach the URL; the app's own `AUTH_MODE` keeps it private. `--max-instances 1` keeps pairing codes on one instance. The `^@^` prefix makes `@` the separator between variables, because `SOURCES` contains commas. To include yfinance, build the image yourself with `docker build --build-arg WITH_YFINANCE=true`, push it to Artifact Registry, and deploy with `--image` instead of `--source`.
4. The command prints an `https://…run.app` URL. HTTPS is automatic. A custom domain is optional (Cloud Run domain mappings or a load balancer).
5. Change settings later with `gcloud run services update tv-terminal --update-env-vars …` or `--update-secrets …`.

## 2b. Fly.io

**Cost.** Fly bills machines by the second while they run. `fly.toml` in this repo sets `auto_stop_machines = "stop"` and `min_machines_running = 0`, so the machine stops when idle and starts on the next request (a few seconds of wake-up). A shared-CPU machine with 512 MB is a few dollars a month even if it never stops; check fly.io/pricing for current rates.

1. Install `flyctl` and sign in: `fly auth login`.
2. Edit `app` in `fly.toml` to a unique name, then from the repo root:
   ```bash
   fly launch --copy-config --no-deploy
   fly secrets set SECRET_KEY="$(openssl rand -hex 32)" ADMIN_PASSWORD='your-admin-password' FRED_API_KEY='your-fred-key'
   fly secrets set AUTH_MODE=pair SOURCES='yieldCurve=fred,ratesFx=fred,calendarWeek=fred,calendarToday=fred,news=rss' \
     RSS_FEEDS='Federal Reserve|https://www.federalreserve.gov/feeds/press_all.xml'
   fly scale count 1
   fly deploy
   ```
   For yfinance, set `WITH_YFINANCE = "true"` under `[build.args]` in `fly.toml`.
3. Your URL is `https://<app>.fly.dev`, with HTTPS included.

## 3. Point the Fire TV at it

- **Silk:** open the URL. In `pair` mode the TV shows a code; on your phone open `https://<your-url>/approve`, enter the code, a name ("living room"), and the admin password. In `token` mode open `https://<your-url>/?token=<TV_TOKEN>` once. Then go full screen. See [FIRE-TV.md](FIRE-TV.md) for screensaver settings.
- **Vega wrapper:** set `PAGE_URL` in `vega-wrapper/src/config.ts` to your URL, build, and install. Pair once on first launch. For later updates, raise `build-number` and use `install-app`, which keeps the cookie so the TV stays paired.

## 4. Quiet hours (save cost)

- The page polls at most every 30 minutes on weekends and from 20:00 to 04:00 ET, and stops polling while the screen is hidden.
- The server holds every panel for at least 30 minutes in the same window (`QUIET_HOURS`, `QUIET_WEEKENDS`, `TERMINAL_TZ`).
- With min instances 0 (Cloud Run) or auto-stop (Fly), the host sleeps between those polls. Turning the TV off at night (Fire TV sleep, or the TV's own schedule) saves the rest.

## Checklist

- [ ] `.env`, keys, and fetched data are not in git (`git status` is clean of them).
- [ ] `AUTH_MODE` is `token` or `pair` on any public URL, with a long random `SECRET_KEY`.
- [ ] Each data source's terms allow your use (DATA-SOURCES.md).
- [ ] `GET /api/health` lists the providers you expect.
