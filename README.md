# CINEMORA

A cinematic movie discovery web app. Browse trending, popular, top-rated and upcoming movies, search and filter, and view cast, crew and trailers. Personal, non-commercial learning project.

Movie data and images are provided by [TMDB](https://www.themoviedb.org). This product uses the TMDB API but is not endorsed or certified by TMDB.

## Status

| Phase | Scope | State |
|---|---|---|
| 1 | Foundation (FastAPI, Nuxt 3, config, error envelope) | Done |
| 2 | TMDB integration (client, cache, endpoints) | Done |
| 3 | Frontend discovery (home, movies, TV, discover, search, detail, credits) | Done |
| 4-7 | Auth, watchlist, reviews, optimization, full docs | Planned |

## Stack

- **Frontend:** Nuxt 3, Vue 3, TypeScript, Tailwind CSS, Pinia, VueUse, Lucide
- **Backend:** Python 3.12, FastAPI, Pydantic, SQLAlchemy, Alembic, HTTPX
- **Data:** MySQL/MariaDB, Redis (falls back to an in-memory cache when Redis is down)
- **External:** TMDB API v3

The TMDB token lives only in the backend. The browser talks to the FastAPI backend, never to TMDB.

## Setup

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows (use source .venv/bin/activate on Linux/macOS)
pip install -r requirements.txt
cp .env.example .env            # then set TMDB_ACCESS_TOKEN and JWT_SECRET_KEY
uvicorn app.main:app --reload   # http://localhost:8000  (docs: /docs)
```

Get a free TMDB **API Read Access Token** at https://www.themoviedb.org/settings/api and put it in `backend/.env` as `TMDB_ACCESS_TOKEN`.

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
cd backend && python -m pytest        # TMDB is mocked, no internet or API key needed
cd frontend && npm test
cd frontend && npx vue-tsc --noEmit   # type check
```

## API

All responses use one envelope: `{ "success", "message", "data", "meta" }`, or on failure `{ "success": false, "message", "error": { "code" } }`.

Main routes under `/api`: `movies/{popular,top-rated,upcoming,now-playing,trending,search,discover}`, `movies/{id}[/credits|/videos|/recommendations|/similar]`, `genres/movie`, `tv/*`, `people/*`, `health`.

## License / data

Application code: personal learning project. TMDB data and images remain property of their owners and are subject to the TMDB terms of use.
