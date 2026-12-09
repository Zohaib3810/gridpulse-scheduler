from pydantic import BaseModel, Field


class VehicleInput(BaseModel):
    id: str = Field(..., examples=["EV-1"])
    arrival: int = Field(..., ge=0, le=23, examples=[18])
    departure: int = Field(..., ge=0, le=23, examples=[7])
    required_kwh: float = Field(..., gt=0, le=120.0, examples=[20.0])


class OptimizationRequest(BaseModel):
    vehicles: list[VehicleInput] = Field(default_factory=list)
    transformer_limit_kw: float = Field(default=15.0, gt=0)
    colony_size: int = Field(default=30, ge=6, le=200)
    iterations: int = Field(default=120, ge=10, le=1000)
    limit: int = Field(default=25, ge=5, le=200)
    tariff: list[float] | None = Field(
        default=None,
        min_length=24,
        max_length=24,
        description="Hourly electricity prices in PKR/kWh.",
    )


class BaselineSummary(BaseModel):
    total_cost: float = Field(description="Total charging cost in PKR.")
    peak_load_kw: float
    hourly_load_kw: list[float]


class OptimizationResponse(BaseModel):
    status: str
    total_cost: float = Field(description="Total charging cost in PKR.")
    objective_score: float = Field(
        description="Optimization objective in PKR, including constraint penalties."
    )
    peak_load_kw: float
    unmet_energy_kwh: float
    hourly_load_kw: list[float]
    schedule_matrix: list[list[float]]
    convergence_history: list[float]
    greedy_baseline: BaselineSummary
    tariff_24h: list[float] = Field(
        description="Hourly electricity prices in PKR/kWh."
    )
    currency: str = Field(description="Currency code used for costs and tariffs.")
