from pydantic import BaseModel


class PointResponse(BaseModel):
    id: int
    t: float
    x: float


class HealthResponse(BaseModel):
    status: str


class InfoResponse(BaseModel):
    name: str
    version: str
    supported_spacetime: str
    scientific_scope: str
    limitations: list[str]


class SprinklingMetadataResponse(BaseModel):
    dimension: str
    duration: float
    seed: int
    expected_points: int
    n_points: int
    spacetime_volume: float
    density: float
    method: str


class SprinklingResponse(BaseModel):
    points: list[PointResponse]
    metadata: SprinklingMetadataResponse


class DimensionEstimateResponse(BaseModel):
    value: float | None
    defined: bool
    reason: str | None
    relation_fraction: float
    relations: int
    possible_pairs: int


SimulationMetadataResponse = SprinklingMetadataResponse


class SimulationResponse(BaseModel):
    points: list[PointResponse]
    relations: int
    dimension_estimate: DimensionEstimateResponse
    metadata: SimulationMetadataResponse


class CausalGraphMetadataResponse(BaseModel):
    expected_points: int
    n_points: int
    relation_count: int
    hasse_edge_count: int
    seed: int
    method: str
    causality: str


class CausalGraphResponse(BaseModel):
    points: list[PointResponse]
    relations: list[list[int]] | None
    hasse_edges: list[list[int]]
    metadata: CausalGraphMetadataResponse


class DimensionMetadataResponse(BaseModel):
    estimator: str
    dimension_range: list[int]
    expected_points: int
    n_points: int
    seed: int
    spacetime_volume: float
    density: float
    warning: str


class DimensionResponse(BaseModel):
    points: list[PointResponse]
    estimate: DimensionEstimateResponse
    metadata: DimensionMetadataResponse


class LongestChainResult(BaseModel):
    length: int
    nodes: list[int]
    interpretation: str


class LongestChainsMetadataResponse(BaseModel):
    expected_points: int
    n_points: int
    seed: int
    all_lmc_element_count: int
    longest_chain_length: int


class LongestChainsResponse(BaseModel):
    points: list[PointResponse]
    chain: LongestChainResult
    chain_edges: list[list[int]]
    all_lmc_nodes: list[int]
    all_lmc_edges: list[list[int]]
    metadata: LongestChainsMetadataResponse


class MonteCarloSummaryResponse(BaseModel):
    count: int
    mean: float | None
    sample_standard_deviation: float | None
    standard_error: float | None
    confidence_95: list[float] | None
    confidence_method: str


class MonteCarloMetadataResponse(BaseModel):
    expected_points_per_trial: int
    trials_requested: int
    starting_seed: int
    seed_increment: int
    seed_modulus: int
    method: str


class MonteCarloResponse(BaseModel):
    dimension_estimates: list[float]
    summary: MonteCarloSummaryResponse
    longest_chain_lengths: list[float]
    chain_length_summary: MonteCarloSummaryResponse
    undefined_trials: int
    metadata: MonteCarloMetadataResponse


class ThicknessSampleResponse(BaseModel):
    thickness: float | None
    undefined_reason: str | None
    longest_chain_length: int
    lmc_element_count: int
    measurement_element_count: int


class ThicknessMetadataResponse(BaseModel):
    spacetime_dimension: int
    duration: float
    expected_points_per_trial: int
    trials_requested: int
    starting_seed: int
    seed_increment: int
    statistic: str
    definition: str
    source: str
    warning: str


class ThicknessResponse(BaseModel):
    points: list[PointResponse]
    lmc_nodes: list[int]
    lmc_edges: list[list[int]]
    longest_chain_length: int
    lmc_element_count: int
    measurement_element_count: int
    thickness: float | None
    undefined_reason: str | None
    statistic: str
    trial_samples: list[ThicknessSampleResponse]
    ensemble: MonteCarloSummaryResponse
    undefined_trials: int
    metadata: ThicknessMetadataResponse


class ScalingPointResponse(BaseModel):
    expected_points: int
    actual_points_summary: MonteCarloSummaryResponse
    thickness_summary: MonteCarloSummaryResponse
    dimension_summary: MonteCarloSummaryResponse
    undefined_thickness_trials: int
    undefined_dimension_trials: int


class ScalingFitResponse(BaseModel):
    slope: float | None
    beta: float | None
    intercept: float | None
    r_squared: float | None
    beta_confidence_95: list[float] | None
    reason: str | None


class ScalingMetadataResponse(BaseModel):
    spacetime_dimension: int
    duration: float
    spacetime_volume: float
    expected_points: list[int]
    trials_per_size: int
    starting_seed: int
    seed_sequence: str
    fit: str
    beta_definition: str
    bootstrap_replicates: int
    bootstrap_valid_replicates: int
    warning: str


class ScalingResponse(BaseModel):
    points: list[ScalingPointResponse]
    fit: ScalingFitResponse
    metadata: ScalingMetadataResponse
