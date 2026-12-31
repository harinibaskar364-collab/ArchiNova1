from fastapi import APIRouter
from backend.app.schemas.schemas import (
    QuantityEstimateRequest,
    QuantityEstimateResponse,
    BudgetEstimateRequest,
    BudgetEstimateResponse
)
from backend.app.services.estimator_service import EstimatorService

router = APIRouter(prefix="/estimate", tags=["Estimators"])


@router.post("/quantity", response_model=QuantityEstimateResponse)
def estimate_quantity(req: QuantityEstimateRequest):
    """
    Preliminary material quantity estimator based on building geometry and standard thumb rules.
    Returns a realistic quantity range with assumptions and disclaimers.
    """
    return EstimatorService.estimate_quantity(req)


@router.post("/budget", response_model=BudgetEstimateResponse)
def estimate_budget(req: BudgetEstimateRequest):
    """
    Material budget planner for Budget, Mid-Range, and Premium finishes.
    Includes category breakdowns, delivery freight estimates, and budget progress.
    """
    return EstimatorService.estimate_budget(req)
