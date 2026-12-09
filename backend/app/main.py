
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.core.logging import configure_logging
from app.core.demo import verify_demo_token

from app.api.routes import (
    auth,
    demo,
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
        demo.router,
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

    @app.middleware("http")
    async def enforce_demo_access(request: Request, call_next):
        authorization = request.headers.get("Authorization", "")
        if authorization.startswith("Bearer demo."):
            token = authorization[len("Bearer "):].strip()
            if verify_demo_token(token) is None:
                return JSONResponse(
                    status_code=401,
                    content={"detail": "Invalid or expired demo token."},
                )

            method = request.method.upper()
            path = request.url.path
            allowed_get_paths = (
                "/api/v1/facilities",
                "/api/v1/medicines",
                "/api/v1/inventory/batches",
                "/api/v1/inventory/summary",
                "/api/v1/consumption",
                "/api/v1/forecasting/predict",
                "/api/v1/forecasting/metrics",
                "/api/v1/expiry/assess",
                "/api/v1/redistribution/network-stock",
                "/api/v1/procurement/recommendation",
                "/api/v1/decision/facility",
                "/api/v1/analytics/network",
            )
            allowed_read = method in {"GET", "HEAD"} and any(
                path == allowed or path.startswith(allowed + "/")
                for allowed in allowed_get_paths
            )
            allowed_simulation = method == "POST" and path == "/api/v1/simulations"

            if not (allowed_read or allowed_simulation or method == "OPTIONS"):
                return JSONResponse(
                    status_code=403,
                    content={"detail": "Demo mode is read-only. This endpoint is unavailable."},
                )

        return await call_next(request)

    register_home_route(app)
    register_routes(app)

    return app


app = create_app()
