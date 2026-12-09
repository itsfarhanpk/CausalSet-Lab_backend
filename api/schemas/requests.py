from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class StrictRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class SprinklingRequest(StrictRequest):
    expected_points: int = Field(
        default=40,
        ge=2,
        le=300,
        description="Expected number of Poisson-distributed interior events, not a fixed count.",
    )
    duration: float = Field(default=1.0, gt=0, le=10)
    seed: int = Field(default=42, ge=0, le=2**32 - 1)


class CausalGraphRequest(SprinklingRequest):
    include_relations: bool = True


class DimensionRequest(SprinklingRequest):
    pass


class LongestChainsRequest(SprinklingRequest):
    pass


class ThicknessRequest(StrictRequest):
    expected_points: int = Field(default=40, ge=3, le=150)
    trials: int = Field(default=10, ge=2, le=20)
    duration: float = Field(default=1.0, gt=0, le=10)
    seed: int = Field(default=42, ge=0, le=2**32 - 1)
    statistic: Literal["all", "middle_third"] = "all"


class MonteCarloRequest(StrictRequest):
    expected_points: int = Field(default=40, ge=3, le=120)
    trials: int = Field(default=10, ge=2, le=30)
    duration: float = Field(default=1.0, gt=0, le=10)
    seed: int = Field(default=42, ge=0, le=2**32 - 1)


class ScalingRequest(StrictRequest):
    expected_points: list[int] = Field(min_length=3, max_length=6)
    trials: int = Field(default=5, ge=2, le=10)
    duration: float = Field(default=1.0, gt=0, le=10)
    seed: int = Field(default=42, ge=0, le=2**32 - 1)

    @field_validator("expected_points")
    @classmethod
    def validate_expected_points(cls, values: list[int]) -> list[int]:
        if any(value < 10 or value > 100 for value in values):
            raise ValueError("Scaling sizes must be between 10 and 100 expected events.")
        if values != sorted(set(values)):
            raise ValueError("Scaling sizes must be unique and strictly increasing.")
        return values
