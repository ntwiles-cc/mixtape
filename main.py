import uvicorn
from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from mixtape.api import endpoints, logs, pending, proxy, services, settings, tapes
from mixtape.core.config import settings as config


def create_app() -> FastAPI:
    app = FastAPI(
        title="Mixtape",
        description="HTTP VCR proxy — record and replay upstream API traffic",
        version="0.1.0",
    )

    # Configure CORS for local development
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "https://localhost:3000",
            "https://localhost:5173",
            "https://127.0.0.1:3000",
            "https://127.0.0.1:5173",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(proxy.router)
    app.include_router(settings.router)
    app.include_router(services.router)
    app.include_router(endpoints.router)
    app.include_router(tapes.router)
    app.include_router(pending.router)
    app.include_router(logs.router)

    return app


app = create_app()


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=config.host,
        port=config.port,
        ssl_keyfile=config.ssl_keyfile,
        ssl_certfile=config.ssl_certfile,
        reload=True,
    )
