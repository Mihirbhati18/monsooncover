"""Illustrative pricing (docs/PRICING.md)."""

import json
from decimal import Decimal

import pytest
from sqlalchemy import func, select

from app.models.audit import AuditEvent
from app.models.user import Role
from app.modules.backtest.engine import DATA_ROOT, IMD, comparison_config, load_observations
from app.modules.pricing.engine import ALL_CITIES, load_curve, price_curve, wilson_interval
from scripts.build_pricing_curve import build
from tests.conftest import auth_headers, make_user

URL = "/api/v1/pricing/curve"


def headers_for(client, db_session, role):
    make_user(db_session, role=role, email="user@test.local")
    return auth_headers(client, email="user@test.local")


class TestMaths:
    def test_premium_is_expected_payout_plus_loading(self):
        point = next(
            item
            for item in price_curve(scope=ALL_CITIES, sum_insured=Decimal("60000"), loading=Decimal("0.5"))
            if item.return_period_years == 5
        )

        # 14 of 60 test seasons paid: 60,000 x 14/60 = 14,000, plus 50%.
        assert point.expected_payout == Decimal("14000")
        assert point.premium == Decimal("21000")
        assert point.premium_low < point.premium < point.premium_high

    def test_wilson_interval_matches_a_published_value(self):
        low, high = wilson_interval(10, 20)

        assert round(low, 3) == Decimal("0.299")
        assert round(high, 3) == Decimal("0.701")

    def test_no_payouts_still_leaves_an_uncertain_price(self):
        low, high = wilson_interval(0, 12)

        assert low == 0
        assert high > Decimal("0.2")


class TestCurveData:
    def test_the_five_year_point_equals_the_published_gauge_backtest(self):
        results = json.loads((DATA_ROOT / "backtest" / "gauge_results.json").read_text(encoding="utf-8"))
        point = next(row for row in load_curve()["scopes"][ALL_CITIES] if row["return_period_years"] == 5)

        for key in ("seasons", "seasons_paid", "floods", "floods_caught", "payouts_without_listed_flood"):
            assert point[key] == results["imd"]["test"][key]

    def test_city_counts_add_up_to_the_total(self):
        scopes = load_curve()["scopes"]
        for index, total in enumerate(scopes[ALL_CITIES]):
            for key in ("seasons", "seasons_paid", "floods", "floods_caught"):
                assert total[key] == sum(rows[index][key] for name, rows in scopes.items() if name != ALL_CITIES)

    def test_a_rarer_threshold_never_pays_more_often(self):
        for rows in load_curve()["scopes"].values():
            paid = [row["seasons_paid"] for row in rows]
            assert paid == sorted(paid, reverse=True)

    @pytest.mark.skipif(not IMD.csv_path("Mumbai").exists(), reason="IMD data is not redistributed; run scripts.fetch_imd_rainfall")
    def test_the_curve_can_be_rebuilt(self):
        config = comparison_config()
        observations = {city: load_observations(city, config, IMD) for city in config["cities"]}
        rebuilt = build(observations, return_periods=[2, 12])

        for scope, rows in load_curve()["scopes"].items():
            assert rebuilt["scopes"][scope] == [rows[0], rows[-1]]


class TestApi:
    def test_a_lender_can_price_one_city(self, client, db_session):
        headers = headers_for(client, db_session, Role.LENDER)
        body = client.get(URL, params={"scope": "Mumbai", "sum_insured": "100000"}, headers=headers).json()

        assert body["scope"] == "Mumbai"
        assert body["points"][0]["seasons"] == 12
        assert list(body["points"][0]["strikes_mm"]) == ["Mumbai"]

    @pytest.mark.parametrize("params", [{"scope": "Atlantis"}, {"sum_insured": "0"}, {"loading": "-0.1"}, {"loading": "2"}])
    def test_bad_inputs_are_refused(self, client, db_session, params):
        headers = headers_for(client, db_session, Role.LENDER)

        assert client.get(URL, params=params, headers=headers).status_code == 422

    def test_a_borrower_and_an_anonymous_caller_are_refused(self, client, db_session):
        headers = headers_for(client, db_session, Role.BORROWER)

        assert client.get(URL, headers=headers).status_code == 403
        assert client.get(URL).status_code == 401

    def test_pricing_writes_nothing(self, client, db_session):
        headers = headers_for(client, db_session, Role.LENDER)
        before = db_session.scalar(select(func.count()).select_from(AuditEvent))
        client.get(URL, headers=headers)

        assert db_session.scalar(select(func.count()).select_from(AuditEvent)) == before
