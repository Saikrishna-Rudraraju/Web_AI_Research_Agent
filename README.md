# AI Web Research Agent

A full-stack AI application that turns a research question into a plan, searches
the web, browses real webpages with Playwright, extracts and summarizes content,
and produces a structured, cited report — showing every step along the way.

**Stack:** Python · FastAPI · Playwright · Next.js · TypeScript · Tailwind CSS · SQLite · Docker

---

## Table of contents

- [How it works](#how-it-works)
- [What you need to add before it fully works](#what-you-need-to-add-before-it-fully-works)
- [Quick start (fastest path, no API keys)](#quick-start-fastest-path-no-api-keys)
- [Full local setup](#full-local-setup)
- [Running with Docker](#running-with-docker)
- [Running tests](#running-tests)
- [Project structure](#project-structure)
- [Deploying it live for free](#deploying-it-live-for-free)
- [Troubleshooting](#troubleshooting)

---

## How it works

1. You ask a research question (e.g. *"Compare FastAPI and Django for an AI startup backend"*).
2. An LLM turns it into a small research plan (2-5 search queries + comparison categories).
3. The backend searches the web for each query and selects the best, most diverse sources.
4. A Playwright-driven browser worker visits each page, extracts the readable content, and takes a screenshot.
5. Each source is summarized individually by the LLM.
6. All summaries are combined into one final report with a comparison table, pros/cons, a recommendation, and numbered source citations.
7. You watch all of this happen live via a progress timeline (Server-Sent Events), and can export the final report as Markdown.

---

## What you need to add before it fully works

The app **runs immediately with zero API keys** using built-in fake providers (see Quick Start below) — good for confirming everything is wired up correctly. To get *real* research results, you need to fill in a few blanks:

### 1. `backend/.env` (copy from `backend/.env.example`)

| Variable | What it's for | Where to get it |
|---|---|---|
| `LLM_PROVIDER` | Set to `anthropic` or `gemini` to use real AI (default: `fake`) | — |
| `ANTHROPIC_API_KEY` | Powers plan generation, summarization, report writing (if `LLM_PROVIDER=anthropic`) | https://console.anthropic.com/settings/keys |
| `GEMINI_API_KEY` | Same, but via Google's Gemini API — **free** (if `LLM_PROVIDER=gemini`) | https://aistudio.google.com/app/apikey |
| `SEARCH_PROVIDER` | Set to `tavily` to use real web search (default: `fake`) | — |
| `TAVILY_API_KEY` | Powers web search | https://tavily.com (free tier available) |

Only set the key that matches your chosen `LLM_PROVIDER` — you don't need both.

Everything else in `.env.example` has sensible defaults and doesn't need to be touched for local development.

> **Nothing else requires a key.** Playwright (browsing), SQLite (storage), and the frontend don't need any external credentials.

---

## Quick start (fastest path, no API keys)

This runs the entire app end-to-end using fake LLM/search providers, so you can confirm your setup works before adding real API keys.

```bash
# 1. Backend
cd backend
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
playwright install --with-deps chromium   # downloads the browser Playwright drives
cp .env.example .env            # defaults already use LLM_PROVIDER=fake, SEARCH_PROVIDER=fake
uvicorn app.main:app --reload   # runs on http://localhost:8000

# 2. Frontend (in a new terminal)
cd frontend
npm install
cp .env.example .env.local      # defaults to http://localhost:8000
npm run dev                     # runs on http://localhost:3000
```

Open **http://localhost:3000**, submit a question, and watch it run with placeholder ("(fake)") content. Once that works, follow the steps below to plug in real API keys.

---

## Full local setup

### Prerequisites

- **Python 3.12+**
- **Node.js 20+** and npm
- **Git**

### Backend setup

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
playwright install --with-deps chromium
```

Copy `.env.example` to `.env` and fill in the blanks:

```bash
cp .env.example .env
```

Edit `backend/.env`. Using Anthropic:

```env
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-...        # <-- your key here
SEARCH_PROVIDER=tavily
TAVILY_API_KEY=tvly-...             # <-- your key here
```

Or using Gemini (free tier at https://aistudio.google.com/app/apikey):

```env
LLM_PROVIDER=gemini
GEMINI_API_KEY=AIza...              # <-- your key here
SEARCH_PROVIDER=tavily
TAVILY_API_KEY=tvly-...             # <-- your key here
```

Run the backend:

```bash
uvicorn app.main:app --reload
```

- API root: http://localhost:8000
- Interactive API docs (Swagger): http://localhost:8000/docs
- Health check: http://localhost:8000/health

The SQLite database file (`research_agent.db`) is created automatically on first run — no manual migration step needed for local dev.

### Frontend setup

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Open http://localhost:3000.

If your backend isn't running on `localhost:8000`, edit `frontend/.env.local`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

---

## Running with Docker

Once you've filled in `backend/.env` with real (or fake) provider settings:

```bash
docker compose up --build
```

- Frontend: http://localhost:3000
- Backend: http://localhost:8000

The backend image bundles Chromium via Playwright, so no separate browser install step is needed in Docker. Note: the backend image is large (~1.5-2GB) because of the bundled browser — this is normal.

To stop:

```bash
docker compose down
```

---

## Running tests

The test suite uses fake LLM/search providers and a stubbed browser service, so **no API keys, network access, or installed browser are required** to run it.

```bash
cd backend
source venv/bin/activate
pytest tests/ -v
```

You should see 23 passing tests covering:
- URL deduplication & domain-diverse source selection
- Content extraction/cleaning fallback chain
- SSRF/URL safety validation (blocks localhost, private IPs, `file://`, `data:`, `javascript:`)
- LLM output schema validation
- Full end-to-end orchestration (success and failure paths)

---

## Project structure

```
ai-research-agent/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI app entrypoint
│   │   ├── core/                    # config, logging, exceptions
│   │   ├── models/                  # SQLModel database models
│   │   ├── schemas/                 # Pydantic request/response/LLM schemas
│   │   ├── providers/
│   │   │   ├── llm/                 # Anthropic + fake LLM implementations
│   │   │   └── search/              # Tavily + fake search implementations
│   │   ├── services/                # orchestration, browser, extraction, etc.
│   │   ├── repositories/            # database access layer
│   │   ├── api/routes/              # research + health endpoints
│   │   └── database/                # async SQLAlchemy session/engine
│   ├── tests/
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── app/                         # Next.js App Router pages
│   ├── components/                  # React components
│   ├── lib/                         # API client, SSE client, types
│   ├── package.json
│   ├── Dockerfile
│   └── .env.example
├── docker-compose.yml
├── .github/workflows/ci.yml
└── README.md
```

---

## Deploying it live for free

Playwright needs a real, always-on server (not a serverless function), and SQLite needs
persistent disk (most free platforms wipe local files on redeploy). Recommended free stack:

| Component | Suggested host | Notes |
|---|---|---|
| Frontend | **Vercel** | Zero-config Next.js deploys, generous free tier |
| Backend | **Render** (free web service) or **Fly.io** | Both support Docker; free tiers may spin down on inactivity (first request after idle will be slow — expected) |
| Database | **Swap SQLite → Postgres** (Supabase or Neon, free tier) | Avoids data loss on redeploy. Just change `DATABASE_URL` in `.env`, no code changes needed since SQLAlchemy is already async/driver-agnostic |

### Steps

1. **Swap the database for Postgres in production.** Change `DATABASE_URL` in your production `.env`:
   ```env
   DATABASE_URL=postgresql+asyncpg://user:password@host:5432/dbname
   ```
   You'll also need `pip install asyncpg` (add it to `requirements.txt`).

2. **Push the backend as a Docker service** to Render/Fly.io. Set these environment variables in the host's dashboard (never commit them):
   - `LLM_PROVIDER=anthropic`, `ANTHROPIC_API_KEY`
   - `SEARCH_PROVIDER=tavily`, `TAVILY_API_KEY`
   - `DATABASE_URL`
   - `CORS_ORIGINS=https://your-frontend-domain.vercel.app`

3. **Deploy the frontend to Vercel.** Set `NEXT_PUBLIC_API_URL` to your live backend URL in Vercel's project settings.

4. **Double-check CORS** — `CORS_ORIGINS` in the backend must include your exact Vercel domain or requests will be blocked.

5. Because free-tier backends often sleep when idle, mention the cold-start delay in your README/demo so it doesn't look broken to someone trying it live.

6. Record a short demo video/GIF regardless — cold starts make a live link an unreliable primary proof of your work for a portfolio.

---

## Troubleshooting

**`Executable doesn't exist at .../chrome-linux/chrome`**
You forgot to install the Playwright browser binary. Run:
```bash
playwright install --with-deps chromium
```

**Every source fails / research always ends in "failed"**
Almost always one of:
- Playwright's Chromium isn't installed (see above)
- No internet access from the machine running the backend
- `SEARCH_PROVIDER=fake` is pointing at demo Wikipedia URLs your network can't reach

**`ANTHROPIC_API_KEY is not set` / `GEMINI_API_KEY is not set` / `TAVILY_API_KEY is not set`**
You set `LLM_PROVIDER=anthropic`/`gemini` or `SEARCH_PROVIDER=tavily` without adding the matching key to `backend/.env`. Either add the key, or switch the provider back to `fake` for local testing.

**`404 NOT_FOUND` / "This model is no longer available" (Gemini)**
Google renames and retires Gemini model IDs fairly often. If the model in your `.env` returns a 404, open https://aistudio.google.com, look at the model picker in a new prompt, and copy whatever model ID is shown there into `GEMINI_MODEL` — that list reflects what's actually available to your account right now, faster than any documentation.

**`503 UNAVAILABLE` ("high demand") from Gemini**
Transient server-side overload, not a config problem. The app automatically retries these (and `429` rate-limit errors) a few times with exponential backoff before giving up — if you still see this in the final failure message, just resubmit the question.

**Every source fails with `NotImplementedError` in `_make_subprocess_transport` (Windows only)**
This is a known Windows + asyncio + Playwright interaction: Playwright launches Chromium as a subprocess, which the default event loop under `uvicorn --reload` doesn't support on Windows. This is already handled in the code — `browser_service.py` runs each page load in a dedicated thread with its own Proactor event loop, independent of uvicorn's main loop. If you see this error anyway, make sure you're running the current version of `browser_service.py` (this fix isn't a `.env` setting — it requires the actual file).

**Frontend loads but nothing happens when I submit a question**
Check `frontend/.env.local` — `NEXT_PUBLIC_API_URL` must point at your running backend. Also check the browser console/network tab for CORS errors, and confirm `CORS_ORIGINS` in `backend/.env` includes your frontend's origin.

**SQLite database seems to reset on every deploy**
Expected on most free hosting platforms — their filesystem isn't persistent across deploys/restarts. Switch to a hosted Postgres (see [Deploying it live for free](#deploying-it-live-for-free)).
