from fastapi import FastAPI

from app.api.routes_chat import router as chat_router
from app.api.routes_risk import router as risk_router
from app.api.routes_admin import router as admin_router
from app.core.logging import init_logging


def get_app() -> FastAPI:
    init_logging()
    app = FastAPI(
        title="FinSight AI API",
        version="0.1.0",
        description="Fintech RAG and risk analysis service skeleton.",
    )

    @app.get("/health", tags=["ops"])
    def healthcheck() -> dict:
        return {"status": "ok"}

    app.include_router(chat_router, prefix="/api")
    app.include_router(risk_router, prefix="/api")
    app.include_router(admin_router, prefix="/api/admin")
    return app


app = get_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
