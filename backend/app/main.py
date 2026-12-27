import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.core.cache import get_cache
from app.core.config import get_settings
from app.core.database import engine
from app.core.dependencies import close_yanz_service
from app.core.exceptions import register_exception_handlers
from app.modules.admin.auth import router as admin_router
from app.modules.anime.controllers.anime_controller import router as anime_router
from app.modules.library.controllers.library_controller import router as library_router
from app.modules.movies.controllers.movie_controller import router as movies_router
from app.modules.preroll.controller import admin_router as preroll_admin_router
from app.modules.preroll.controller import public_router as preroll_router
from app.modules.search.controllers.search_controller import router as search_router
from app.modules.tv.controllers.tv_controller import router as tv_router
from app.utils.responses import success_body


@asynccontextmanager
async def lifespan(_: FastAPI):
    yield
    await close_yanz_service()


def create_app() -> FastAPI:
    settings = get_settings()
    logging.basicConfig(
        level=settings.log_level, format="%(asctime)s %(levelname)s %(name)s: %(message)s"
    )

    # httpx logs full request URLs at INFO, which would write the Yanz API key to the logs.
    logging.getLogger("httpx").setLevel(logging.WARNING)

    app = FastAPI(title=f"{settings.app_name} API", version="0.1.0", debug=settings.debug, lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_exception_handlers(app)

    for r in (
        movies_router, tv_router, anime_router, search_router, library_router,
        preroll_router, admin_router, preroll_admin_router,
    ):
        app.include_router(r, prefix="/api")

    @app.get("/api/health", tags=["system"])
    async def health():
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            db_ok = True
        except Exception:
            db_ok = False
        cache_ok = await get_cache().ping()
        data = {
            "status": "ok" if db_ok and cache_ok else "degraded",
            "database": "up" if db_ok else "down",
            "redis": "up" if cache_ok else "down",
            "yanz_configured": bool(settings.yanz_api_key),
        }
        return success_body("Health check", data)

    return app


app = create_app()
