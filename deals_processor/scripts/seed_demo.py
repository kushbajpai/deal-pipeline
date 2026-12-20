"""Fill a running local API with demo deals and an IC memo.

Usage (API running on http://localhost:8000):
    python scripts/seed_demo.py [--api http://localhost:8000]

Logs in as the seeded demo admin. For local demos only.
"""

import argparse
import json
import urllib.request

DEALS = [
    ("Northwind Payments", "Seed", 750_000, "Sourced"),
    ("Helios Grid", "Series A", 3_000_000, "Sourced"),
    ("Ledgerline", "Seed", 1_200_000, "Screen"),
    ("Quanta Risk", "Series A", 4_000_000, "Screen"),
    ("Atlas Treasury", "Series B", 8_000_000, "Diligence"),
    ("Kestrel Credit", "Series A", 5_000_000, "IC"),
    ("Orbit Clearing", "Series B", 10_000_000, "Invested"),
    ("Fernway Insure", "Seed", 500_000, "Passed"),
]

TEAM = [
    ("priya.analyst@example.com", "Priya Analyst", "analyst"),
    ("rahul.analyst@example.com", "Rahul Analyst", "analyst"),
    ("meera.partner@example.com", "Meera Partner", "partner"),
]

MEMO = {
    "summary": "Kestrel Credit underwrites SME working-capital loans using real-time invoice data.",
    "market": "Indian SME credit gap estimated in the hundreds of billions of USD; incumbents underwrite on collateral.",
    "product": "API-first lending stack: invoice ingestion, risk scoring and automated disbursal.",
    "traction": "Disbursed to 1,200 SMEs in 18 months with sub-2% 90-day delinquency.",
    "risks": "Credit cycle exposure; regulatory changes to digital lending rules.",
    "open_questions": "Unit economics at 3x volume? Concentration in top 3 anchor buyers?",
}


def call(api, method, path, body=None, token=None):
    req = urllib.request.Request(api + path, method=method, data=json.dumps(body).encode() if body else None)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read() or "null")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--api", default="http://localhost:8000")
    api = parser.parse_args().api

    token = call(api, "POST", "/auth/login", {"email": "admin@default.com", "password": "admin123"})["access_token"]
    for name, rnd, check, stage in DEALS:
        deal = call(api, "POST", "/deals", {"name": name, "owner": "admin@default.com", "round": rnd, "check_size": check}, token)
        if stage != "Sourced":
            call(api, "POST", f"/deals/{deal['id']}/move", {"stage": stage}, token)
        if name == "Kestrel Credit":
            call(api, "POST", f"/deals/{deal['id']}/memos", MEMO, token)
    for email, full_name, role in TEAM:
        user = call(api, "POST", "/auth/register", {"email": email, "password": "demo-password-123", "full_name": full_name})
        call(api, "PUT", f"/users/{user['user']['id']}/role", {"role": role}, token)
    print(f"Seeded {len(DEALS)} demo deals and {len(TEAM)} demo users.")


if __name__ == "__main__":
    main()
