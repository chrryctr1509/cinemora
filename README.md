# CINEMORA

A cinematic movie discovery web app. Browse trending and popular movies and TV series, search by title, see seasons and recommendations, and watch a small library of free films. Personal, non-commercial learning project.

Film metadata is retrieved through [Yanz API](https://www.yanzapi.my.id); the data and posters originate from [TMDB](https://www.themoviedb.org). CINEMORA is not endorsed or certified by TMDB.

## Status

| Phase | Scope | State |
|---|---|---|
| 1 | Foundation (FastAPI, Nuxt 3, config, error envelope) | Done |
| 2 | Yanz API integration (client, cache, endpoints) | Done |
| 3 | Frontend discovery (home, movies, TV, search, detail, credits) | Done |
| 4-7 | Auth, watchlist, reviews, optimization, full docs | Planned |

## Stack

- **Frontend:** Nuxt 3, Vue 3, TypeScript, Tailwind CSS, Pinia, VueUse, Lucide
- **Backend:** Python 3.12, FastAPI, Pydantic, SQLAlchemy, Alembic, HTTPX
- **Data:** MySQL/MariaDB, Redis (falls back to a local SQLite cache file when Redis is down)
- **External:** Yanz API (film metadata)

The Yanz API key lives only in the backend. The browser talks to the FastAPI backend, never to Yanz.

## Setup

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows (use source .venv/bin/activate on Linux/macOS)
pip install -r requirements.txt
cp .env.example .env            # then set YANZ_API_KEY and JWT_SECRET_KEY
uvicorn app.main:app --reload   # http://localhost:8000  (docs: /docs)
```

Get a key at https://www.yanzapi.my.id/akun and put it in `backend/.env` as `YANZ_API_KEY`.

The free plan allows **50 requests per day**. Responses are therefore cached for 12 hours
(`YANZ_CACHE_TTL_SECONDS`), the cache survives restarts, and expired entries are served when the quota runs out.
Only metadata is used; the player and embed links in Yanz responses are dropped.

### Frontend

```bash
cd frontend
npm install
cp .env.example .env            # NUXT_PUBLIC_API_BASE=http://localhost:8000/api
npm run dev                     # http://localhost:3000
```

### Optional: local vhost (Laragon/Apache)

Proxy `/api` to port 8000 and everything else to port 3000. Set `NUXT_PUBLIC_API_BASE=http://<your-host>/api`
and add the host to `vite.server.allowedHosts` in `frontend/nuxt.config.ts`.

## Tests

```bash
cd backend && python -m pytest        # Yanz is mocked, no internet or API key needed
cd frontend && npm test
cd frontend && npx vue-tsc --noEmit   # type check
```

## API

All responses use one envelope: `{ "success", "message", "data", "meta" }`, or on failure `{ "success": false, "message", "error": { "code" } }`.

Main routes under `/api`: `movies/{trending,popular}`, `movies/{id}[/recommendations]`, `tv/popular`, `tv/{id}[/recommendations|/seasons/{n}]`, `search`, `library`, `health`.

## Data

TMDB data and images remain property of their owners and are subject to the TMDB terms of use.
