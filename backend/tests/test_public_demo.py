"""The public live demo and single-container hosting."""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

import scripts.seed_demo
from app.core.config import settings
from app.core.site import mount_site
from app.models.user import Role
from app.modules.settlement.deps import get_insurer_adapter
from tests.conftest import auth_headers, make_user


@pytest.fixture()
def lender(client, db_session):
    make_user(db_session, role=Role.LENDER, email="lender@test.local")
    return auth_headers(client, email="lender@test.local")


@pytest.fixture()
def public_demo(monkeypatch):
    monkeypatch.setattr(settings, "public_demo", True)


@pytest.fixture()
def seed_calls(monkeypatch):
    # The real seed drops tables in the configured database, so never run it here.
    calls = []
    monkeypatch.setattr(scripts.seed_demo, "seed", lambda *, reset: calls.append(reset))
    return calls


def test_restart_does_not_exist_outside_the_public_demo(client, lender, seed_calls):
    assert client.get("/api/v1/demo").json() == {"public_demo": False}
    assert client.post("/api/v1/demo/restart", headers=lender).status_code == 404
    assert seed_calls == []


def test_restart_needs_a_signed_in_visitor(client, public_demo, seed_calls):
    assert client.post("/api/v1/demo/restart").status_code == 401
    assert seed_calls == []


def test_restart_reseeds_and_clears_the_sandboxes(client, lender, public_demo, seed_calls):
    adapter = get_insurer_adapter()
    adapter.submit_trigger_candidate(policy_snapshot_reference="X", trigger_evidence={}, idempotency_key="k")

    assert client.post("/api/v1/demo/restart", headers=lender).status_code == 204
    assert seed_calls == [True]
    assert adapter._submissions == {}


@pytest.mark.parametrize("path", ["/api/v1/borrowers", "/api/v1/loans", "/api/v1/evidence"])
def test_visitors_cannot_add_records(client, lender, public_demo, path):
    response = client.post(path, json={}, headers=lender)

    assert response.status_code == 403
    assert "public demo" in response.json()["detail"]


class TestSite:
    @pytest.fixture()
    def site(self, tmp_path):
        dist = tmp_path / "dist"
        (dist / "assets").mkdir(parents=True)
        (dist / "index.html").write_text("the app")
        (dist / "assets" / "app.js").write_text("script")
        (tmp_path / "secret.txt").write_text("private")
        app = FastAPI()
        mount_site(app, dist)
        return TestClient(app)

    @pytest.mark.parametrize(("path", "body"), [("/", "the app"), ("/pricing", "the app"), ("/assets/app.js", "script")])
    def test_pages_and_files_are_served(self, site, path, body):
        assert site.get(path).text == body

    @pytest.mark.parametrize("path", ["/api/v1/unknown", "/assets/missing.js"])
    def test_unknown_api_and_asset_paths_are_404(self, site, path):
        assert site.get(path).status_code == 404

    @pytest.mark.parametrize("path", ["/%2e%2e/secret.txt", "/..%2fsecret.txt", "/assets/..%2f..%2fsecret.txt"])
    def test_files_outside_the_site_are_never_served(self, site, path):
        assert "private" not in site.get(path).text
