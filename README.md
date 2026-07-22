# AI Web Research Agent

I built this to see how far I could push a "research assistant" agent past the usual chatbot demo: instead of just answering from memory, it actually plans a search, opens real webpages with a headless browser, reads them, and writes up a report with sources you can click through to verify.

Stack: FastAPI + Playwright on the backend, Next.js + TypeScript on the frontend, SQLite for local dev (Postgres in production), Docker for deployment.

## What it actually does

You type in a question something like "compare FastAPI and Django for an AI startup" and the agent:

1. Turns that into a small search plan (a handful of search queries, plus categories to compare if it's a comparison-style question)
2. Runs those queries through a search API and picks a diverse set of sources, not just the top 5 results from one query
3. Opens each page with Playwright, waits for it to load, and pulls out the actual readable content (stripping nav bars, cookie banners, footers, all the junk)
4. Summarizes each source individually — this keeps prompts small and means you can actually see what the agent extracted from each page, rather than a black box
5. Combines everything into a final report: executive summary, key findings, a comparison table if relevant, pros/cons, a recommendation, and numbered citations back to the actual sources
6. You can export that report as Markdown or PDF

The whole thing streams live progress to the UI as it works — you can watch it search, then read source 1 of 5, source 2 of 5, and so on, instead of staring at a spinner.

## Before you touch any code

Grab two things:

- A Gemini API key (free) at https://aistudio.google.com/app/apikey
- A Tavily search API key (also has a free tier) at https://tavily.com

You genuinely don't need either of these to poke around locally, though — there's a "fake" mode built in (more on that below) that runs the whole pipeline with canned responses, no keys, no network calls. Good for confirming your setup works before you plug in real credentials.

## Running it locally

### Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
```

Copy the env template and fill it in:

```bash
cp .env.example .env
```

For a quick first run with no API keys, just leave the defaults (`LLM_PROVIDER=fake`, `SEARCH_PROVIDER=fake`) and start the server:

```bash
uvicorn app.main:app --reload
```

Once you're ready for real results, edit `.env`:

```env
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-3.1-flash-lite
SEARCH_PROVIDER=tavily
TAVILY_API_KEY=your_key_here
```

(A note on the model name — Google renames these fairly often. If `gemini-3.1-flash-lite` 404s by the time you read this, open aistudio.google.com, check what's in the model picker, and swap in whatever's current.)

API docs land at `http://localhost:8000/docs` once it's running.

### Frontend

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

Goes to `http://localhost:3000` by default. If your backend's running somewhere other than `localhost:8000`, point `NEXT_PUBLIC_API_URL` in `.env.local` at wherever it actually is.

## Running the tests

```bash
cd backend
source venv/bin/activate
pytest tests/ -v
```

32 tests, all running against fake providers and mocked browser calls — no API keys or real network access needed. Covers the search dedup/selection logic, content extraction fallback chain, the SSRF guard on the browser service, LLM output validation, and the full orchestration pipeline (both success and failure paths).

## Docker

```bash
docker compose up --build
```

Frontend on :3000, backend on :8000. Heads up that the backend image is big — 1.5-2GB — because it bundles Chromium.

## Project layout

```
backend/app/
  main.py                 entrypoint
  core/                   config, logging, exceptions
  models/                 SQLModel database models
  schemas/                Pydantic request/response + LLM output schemas
  providers/
    llm/                  Gemini + Anthropic + fake implementations
    search/               Tavily + fake implementation
  services/                the actual pipeline logic
  repositories/            database access
  api/routes/              FastAPI endpoints

frontend/
  app/                     Next.js pages
  components/              UI pieces
  lib/                     API client, SSE client, types
```

The provider stuff is deliberately abstracted behind an interface (`LLMClient`, `SearchProvider`) so swapping Gemini for Anthropic, or Tavily for something else, doesn't touch anything in `services/`. That's also why there's a `fake` option for both — the orchestration logic gets fully tested without hitting a real API.

## Deploying this for free

This was the part that actually took the most trial and error, so here's what worked.

**The two things that make this harder than a typical hobby deploy:** Playwright needs a real always-on process (not a serverless function — it can't launch a subprocess in a lot of serverless environments), and SQLite doesn't survive redeploys on most free hosts since their filesystem gets wiped.

What I ended up with:

- **Frontend → Vercel.** Point it at the `frontend` folder as the root directory, set `NEXT_PUBLIC_API_URL` to wherever the backend ends up.
- **Backend → Render**, free web service, Docker environment, root directory `backend`.
- **Database → Supabase** (free Postgres). Swap `DATABASE_URL` to point at it instead of SQLite.

A few gotchas I hit, in case they save you time:

- Render's build environment can land on a newer Debian release than Playwright's dependency installer expects, and the font package names it tries to `apt-get install` (`ttf-unifont`, `ttf-ubuntu-font-family`) don't exist anymore on that release. Fix is to pin the Dockerfile's base image to `python:3.12-slim-bookworm` specifically, rather than the floating `python:3.12-slim` tag.
- Supabase's direct connection string resolves to an IPv6-only address by default, and Render doesn't support outbound IPv6. Use Supabase's **session pooler** connection string instead (there's a toggle for this in their "Connect" panel) — it's IPv4-compatible.
- If your Supabase password has special characters, they need to be percent-encoded in the connection string (`@` → `%40`, and so on) or the URL just won't parse correctly.
- Postgres and SQLite disagree about timezone-aware timestamps. SQLite doesn't care; Postgres does, and will throw `can't subtract offset-naive and offset-aware datetimes` if your datetime columns aren't explicitly marked `timezone=True`. Already handled in this codebase (see `models.py`), just flagging it since it's a genuinely confusing error if you hit it fresh.
- Free-tier Render spins the backend down after inactivity. First request after it's been idle takes 30-60 seconds to wake back up — not a bug, just how the free tier works.

Once both are deployed, go back and set `CORS_ORIGINS` on the backend to your actual Vercel URL (not the placeholder), or the frontend will get blocked by CORS the moment you try to use it.

## Things that could be added

- Report regeneration without re-running the whole search
- Task cancellation mid-run
- A "compare this run to a previous one" view
- Bulk export of all history at once

Deliberately left out for now: user accounts, multi-agent anything, background job scheduling didn't feel necessary for what this is trying to demonstrate, and every one of those adds a lot of surface area for not much payoff.
