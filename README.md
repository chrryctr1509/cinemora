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

Request limits depend on your Yanz plan (free: 50 per day, Bisnis: 600 per minute). Responses are cached for 12 hours
(`YANZ_CACHE_TTL_SECONDS`), the cache survives restarts, and expired entries are served when the quota runs out.
Metadata is cached, while playback HTML is fetched on demand through backend proxy routes. The browser never receives the Yanz API key.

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

Main routes under `/api`: `movies/{trending,popular}`, `movies/{id}[/recommendations|/player]`, `tv/popular`, `tv/{id}[/recommendations|/seasons/{n}|/player]`, `anime/{home,latest,search}`, `anime/titles/{slug}`, `search`, `library`, `health`. Player routes return HTML and are intended for iframe use. Movie playback accepts `server=vidy|embedmaster|vidsrc|vidlink`; TV playback also accepts `season` and `episode`.

## License / data

Application code: personal learning project. TMDB data and images remain property of their owners and are subject to the TMDB terms of use.


## Yanz playback

Movie detail pages include **Watch with Yanz**. TV detail pages load seasons on demand; choose an episode to open the embedded player. The player server can be switched between Vidy, EmbedMaster, VidSrc, and VidLink.

Playback is proxied through the backend:

- `GET /api/movies/{movie_id}/player?server=vidy`
- `GET /api/tv/{series_id}/player?season=1&episode=1&server=vidy`

These routes return `text/html` for iframe display. The backend sends the Yanz API key to Yanz as a query parameter; the key is not placed in the browser iframe URL. Player availability, subtitles, and advertising are controlled by the third-party provider. Use only content you are authorized to access or distribute.


## Anime

The **Anime** menu (`/anime`) offers featured sections, latest releases, search and detail pages. It is a catalog only: the anime streams offered by Yanz come from a fan-sub site without documented distribution rights, so player and download links are dropped in `backend/app/integrations/yanz/anime.py`. Detail pages link to a title search on official services instead.


## Anime episode player

Anime detail responses include each episode's `slug` when the upstream API provides it.
The frontend renders a player and episode selector on `/anime/{slug}`. The iframe points to
the backend proxy route:

`GET /api/anime/episodes/{episode_slug}/player?server=1`

The backend requests Yanz `/anime/embed` and keeps `YANZ_API_KEY` server-side. Configure
`YANZ_API_KEY` in the backend environment; do not put the key in frontend environment
variables or browser URLs. The upstream embed server accepts numeric server IDs starting
at 1; the frontend currently exposes servers 1–3.


## Ads

`/admin` manages two kinds of ads, with a live preview on the real pages: image or video ads (file or YouTube) that
play in the player before a film, and image banners on chosen pages (top, middle, bottom, sticky or popup). Set `ADMIN_PASSWORD` (at least 12 characters) in `backend/.env`; without it the page is off.
Changing the password signs out every session. Ads and uploads live in `backend/.cache/preroll`, which is on the
`backend-cache` volume in Docker. An ad that fails to load never blocks the film.
