# Trader Joe's Chips & Dips Ranker

A multi-source data project that scrapes Reddit, blogs, YouTube, and Trader Joe's
Customer Choice Awards to rank Trader Joe's chips and dips, plus the best
chip + dip combinations.

## Stack

- **Backend / pipeline**: Python 3.11, FastAPI, SQLAlchemy, PRAW, BeautifulSoup,
  spaCy, VADER, rapidfuzz, Typer
- **Frontend**: Next.js 14 (App Router), TypeScript, Tailwind CSS
- **DB**: SQLite locally; Postgres-ready via `DATABASE_URL`

## Quick start

```bash
# 1. Backend (from repo root)
python -m venv .venv && source .venv/bin/activate
pip install -e .

cp .env.example .env   # fill in Reddit creds

# 2. Initialize DB + seed catalog
tj seed

# 3. Scrape sources (each can run independently)
tj scrape stub      # quick preview using bundled fixture (no creds needed)
tj scrape cca
tj scrape blogs
tj scrape youtube
tj scrape reddit    # requires REDDIT_* in .env

# 4. Score
tj score

# 5. Serve API
tj serve         # http://localhost:8000

# 6. Frontend (separate terminal)
cd frontend
npm install
npm run dev      # http://localhost:3000
```

## Reddit credentials

The Reddit scraper uses [PRAW](https://praw.readthedocs.io/). Create a free
"script" app at <https://www.reddit.com/prefs/apps> and put the values in `.env`:

```
REDDIT_CLIENT_ID=...
REDDIT_CLIENT_SECRET=...
REDDIT_USER_AGENT=tj-ranker by u/yourname
```

## Project layout

```
backend/
  scrapers/        reddit, customer_choice, blogs, youtube
  pipeline/        normalize, sentiment, cooccurrence, score
  db/              SQLAlchemy models + session
  api/             FastAPI app + routes
  cli.py           Typer CLI entrypoint (`tj`)
  weights.toml     Tunable scoring weights
frontend/          Next.js app (chips, dips, combos pages)
data/
  products_seed.json    canonical TJ chip + dip catalog
  db.sqlite             local database (gitignored)
```

## Scoring

Transparent, tunable formula in `backend/weights.toml`:

```
score = w_mentions * log(mention_count + 1)
      + w_sentiment * avg_sentiment
      + w_recency  * recency_decay
      + w_authority * authority_boost
```

`authority_boost` adds weight for Customer Choice Award winners, established
blogs, and high-upvote Reddit threads.

## Notes / honest caveats

- Trader Joe's does **not** publish review counts or purchase frequency.
  We use *mention frequency* across public sources as a proxy and surface
  this on the site.
- Blog HTML changes break scrapers; each scraper is small and isolated so
  they're easy to fix.
- Instagram + TikTok are out of scope for v1 (auth-walled / ToS-fragile).
