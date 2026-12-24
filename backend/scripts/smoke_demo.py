"""Walks a running server through the whole demo, twice with a restart.

    python -m scripts.smoke_demo http://localhost:8080

The restart needs PUBLIC_DEMO; without it the steps run once. It writes to
the server it is pointed at, so only use it on a throwaway one.
"""

import sys

import httpx

SNAPSHOT = "MC-PS-2026-0142-v1"


def sign_in(http: httpx.Client, role: str) -> dict:
    form = {"username": f"{role}@demo.monsooncover.local", "password": "demo-pass-123"}
    token = http.post("/api/v1/auth/login", data=form).raise_for_status().json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def walk(http: httpx.Client) -> None:
    lender, insurer = sign_in(http, "lender"), sign_in(http, "insurer")

    def post(path: str, headers: dict, body: dict | None = None) -> dict:
        return http.post(f"/api/v1{path}", headers=headers, json=body).raise_for_status().json()

    evaluation = post("/triggers/replay", lender, {"snapshot_reference": SNAPSHOT, "correlation_id": "EVENT-SMOKE"})
    assert evaluation["outcome"] == "TRIGGER_CANDIDATE"
    request = post(f"/settlement/insurer-requests/{evaluation['id']}", lender)

    decision = {"outcome": "APPROVED", "reason": "Approved by the smoke test", "approved_amount": "40000.00", "currency": "INR"}
    path = f"/settlement/insurer-requests/{request['id']}/decision"
    assert http.post(f"/api/v1{path}", headers=lender, json=decision).status_code == 403
    decided = post(path, insurer, decision)

    payout = post(f"/settlement/payouts/{decided['id']}", lender)
    post(f"/settlement/postings/{payout['id']}", lender)
    result = post(f"/settlement/reconciliations/{payout['id']}", lender)
    assert "RECONCILED" in result.values(), result

    points = http.get("/api/v1/pricing/curve", headers=lender).raise_for_status().json()["points"]
    assert len(points) == 11


def main(url: str) -> None:
    with httpx.Client(base_url=url, timeout=30) as http:
        page = http.get("/pricing").raise_for_status()
        assert '<div id="root">' in page.text
        walk(http)
        print("Demo steps completed.")
        if http.get("/api/v1/demo").json()["public_demo"]:
            lender = sign_in(http, "lender")
            http.post("/api/v1/demo/restart", headers=lender).raise_for_status()
            assert http.get("/api/v1/triggers", headers=lender).json() == []
            walk(http)
            print("Restarted and completed again.")


if __name__ == "__main__":
    main(sys.argv[1])
