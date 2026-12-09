from fastapi import APIRouter

from api.schemas.responses import HealthResponse, InfoResponse

router = APIRouter(tags=["health"])
info_router = APIRouter(tags=["information"])


@router.get("/health", response_model=HealthResponse)
def health() -> dict[str, str]:
    return {"status": "ok"}


@info_router.get("/info", response_model=InfoResponse)
def info() -> dict[str, object]:
    return {
        "name": "CausalSet Lab API",
        "version": "0.1.0",
        "supported_spacetime": "1+1D Minkowski",
        "scientific_scope": "Poisson sprinkling, strict causal order, Hasse reduction, all longest-chain elements, Myrheim-Meyer estimate, 1+1D LMC thickness, and bounded scaling analysis",
        "limitations": [
            "The 26-section scientific master specification was not provided.",
            "The thickness prototype is limited to 1+1D flat Minkowski spacetime and does not reproduce the paper's 2D–4D numerical study.",
            "No ML prediction endpoint is exposed because no validated model is available.",
        ],
    }
