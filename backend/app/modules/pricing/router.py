"""Read-only HTTP surface for the illustrative premium estimate."""

from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.models.user import Role, User
from app.modules.auth.deps import require_role
from app.modules.pricing.engine import ALL_CITIES, load_curve, price_curve
from app.schemas.pricing import PricingCurveRead

router = APIRouter(prefix="/pricing", tags=["pricing"])

VIEWERS = require_role(Role.LENDER, Role.ADMIN, Role.INSURER)


@router.get("/curve", response_model=PricingCurveRead)
def get_pricing_curve(
    scope: str = ALL_CITIES,
    sum_insured: Decimal = Query(default=Decimal("40000"), ge=1000, le=10_000_000),
    loading: Decimal = Query(default=Decimal("0.3"), ge=0, le=1),
    _user: User = Depends(VIEWERS),
):
    """Estimated premium at every payout threshold in the gauge backtest.
    An estimate for discussion only; it changes no policy, loan or claim."""

    curve = load_curve()
    if scope not in curve["scopes"]:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Unknown scope '{scope}'. Use one of: {', '.join(curve['scopes'])}.",
        )
    return {
        "scope": scope,
        "available_scopes": list(curve["scopes"]),
        "test_years": curve["test_years"],
        "designed_return_period_years": curve["designed_return_period_years"],
        "sum_insured": sum_insured,
        "loading": loading,
        "points": price_curve(scope=scope, sum_insured=sum_insured, loading=loading),
    }
