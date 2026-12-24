from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class PricedPointRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    return_period_years: int
    strikes_mm: dict[str, str]
    seasons: int
    seasons_paid: int
    floods: int
    floods_caught: int
    payouts_without_listed_flood: int
    expected_payout: Decimal
    premium: Decimal
    premium_low: Decimal
    premium_high: Decimal


class PricingCurveRead(BaseModel):
    scope: str
    available_scopes: list[str]
    test_years: list[int]
    designed_return_period_years: int
    sum_insured: Decimal
    loading: Decimal
    points: list[PricedPointRead]
