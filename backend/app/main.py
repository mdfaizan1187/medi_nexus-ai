
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.logging import configure_logging

from app.api.routes import (
    auth,
    facilities,
    medicines,
    inventory,
    consumption,
    suppliers,
    forecasting,
    expiry,
    redistribution,
    procurement,
    decision,
    simulations,
    analytics,
    alerts,
    health,
)


def register_routes(app: FastAPI) -> None:
    """Register all application API routes."""

    app.include_router(health.router)

    routers = [
        auth.router,
        facilities.router,
        medicines.router,
        inventory.router,
        consumption.router,
        suppliers.router,
        forecasting.router,
        expiry.router,
        redistribution.router,
        procurement.router,
        decision.router,
        simulations.router,
        analytics.router,
        alerts.router,
    ]

    for router in routers:
        app.include_router(router, prefix="/api/v1")


def register_home_route(app: FastAPI) -> None:
    """Register the root homepage endpoint."""

    @app.get("/", tags=["Home"])
    def home():
        return {
            "project": "MediNexus AI",
            "status": "running",
            "message": "Healthcare Intelligence API",
            "docs": "/docs",
        }


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""

    configure_logging()
    settings = get_settings()

    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="Predictive healthcare medicine supply intelligence API",
        debug=settings.DEBUG,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins(),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_home_route(app)
    register_routes(app)

    return app


app = create_app()
