from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.controllers.errors import configurar_erros
from app.core.config import Settings
from app.core.database import criar_banco
from app.services.routes import montar_rotas


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        engine, app.state.sessoes = criar_banco(settings)
        try:
            yield
        finally:
            engine.dispose()

    app = FastAPI(
        title="Gestão de Avaliações",
        version="1.0.0",
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
        redirect_slashes=False,
        lifespan=lifespan,
    )
    app.state.settings = settings
    configurar_erros(app)
    app.include_router(montar_rotas())
    return app
