import os
from urllib.parse import urlsplit

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routes import (
    causal_graph,
    dimensions,
    geodesics,
    health,
    monte_carlo,
    scaling,
    simulations,
    thickness,
)
from api.routes.health import info_router

DEFAULT_ALLOWED_ORIGINS = (
    "http://localhost:3000",
    "https://causalsetlabfrontend.vercel.app",
)


def _allowed_origins() -> list[str]:
    configured = os.getenv("ALLOWED_ORIGINS", "")
    candidates = [*DEFAULT_ALLOWED_ORIGINS, *configured.split(",")]
    origins = []
    for candidate in candidates:
        origin = candidate.strip().rstrip("/")
        if not origin:
            continue
        if origin == "*":
            raise ValueError("ALLOWED_ORIGINS must not contain a wildcard origin.")
        parsed = urlsplit(origin)
        if (
            parsed.scheme not in {"http", "https"}
            or not parsed.netloc
            or parsed.username is not None
            or parsed.password is not None
            or parsed.path
            or parsed.query
            or parsed.fragment
        ):
            raise ValueError(f"Invalid frontend origin in ALLOWED_ORIGINS: {candidate!r}")
        if origin not in origins:
            origins.append(origin)
    return origins


app = FastAPI(
    title="CausalSet Lab API",
    description="Reproducible, bounded causal-set calculations in 1+1D Minkowski spacetime.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=_allowed_origins(),
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)

app.include_router(health.router, prefix="/api")
app.include_router(info_router, prefix="/api/v1")
app.include_router(simulations.router, prefix="/api/v1")
app.include_router(causal_graph.router, prefix="/api/v1")
app.include_router(dimensions.router, prefix="/api/v1")
app.include_router(geodesics.router, prefix="/api/v1")
app.include_router(thickness.router, prefix="/api/v1")
app.include_router(monte_carlo.router, prefix="/api/v1")
app.include_router(scaling.router, prefix="/api/v1")
