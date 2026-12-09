from fastapi import APIRouter, HTTPException

from api.schemas.requests import CausalGraphRequest
from api.schemas.responses import CausalGraphResponse
from core.causal_relations import edge_list, hasse_matrix, relation_matrix
from core.sprinkling import SprinklingLimitExceeded, poisson_sprinkle

router = APIRouter(tags=["causal graph"])


@router.post("/causal-graph", response_model=CausalGraphResponse)
def causal_graph(request: CausalGraphRequest) -> dict[str, object]:
    try:
        points = poisson_sprinkle(
            request.expected_points,
            request.duration,
            request.seed,
        )
    except SprinklingLimitExceeded as error:
        raise HTTPException(status_code=413, detail=str(error)) from error
    relations = relation_matrix(points)
    reduced = hasse_matrix(relations)
    return {
        "points": points,
        "relations": edge_list(relations) if request.include_relations else None,
        "hasse_edges": edge_list(reduced),
        "metadata": {
            "expected_points": request.expected_points,
            "n_points": len(points),
            "relation_count": int(relations.sum()),
            "hasse_edge_count": int(reduced.sum()),
            "seed": request.seed,
            "method": "Poisson sprinkling with strict timelike precedence.",
            "causality": "Strict timelike precedence in flat 1+1D Minkowski spacetime.",
        },
    }
