"""API tests for the deal pipeline endpoints."""

import pytest

DEAL = {"name": "Acme Robotics", "owner": "analyst@example.com", "round": "Series A", "check_size": 2_000_000}


def _create(client, headers, **overrides):
    response = client.post("/deals", json={**DEAL, **overrides}, headers=headers)
    assert response.status_code == 201, response.text
    return response.json()


@pytest.mark.unit
def test_deals_require_authentication(client):
    assert client.get("/deals").status_code in (401, 403)


@pytest.mark.unit
def test_list_deals_empty(client, auth_headers):
    response = client.get("/deals", headers=auth_headers)
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.unit
def test_create_deal_defaults_to_sourced(client, auth_headers):
    deal = _create(client, auth_headers)
    assert deal["name"] == "Acme Robotics"
    assert deal["stage"] == "Sourced"
    assert deal["status"] == "active"
    assert "id" in deal and "created_at" in deal


@pytest.mark.unit
@pytest.mark.parametrize("bad", [{"name": ""}, {"check_size": -5}, {"stage": "Unknown"}])
def test_create_deal_validation_error(client, auth_headers, bad):
    response = client.post("/deals", json={**DEAL, **bad}, headers=auth_headers)
    assert response.status_code == 422


@pytest.mark.unit
def test_get_deal(client, auth_headers):
    deal = _create(client, auth_headers)
    response = client.get(f"/deals/{deal['id']}", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["name"] == "Acme Robotics"


@pytest.mark.unit
def test_get_deal_not_found(client, auth_headers):
    assert client.get("/deals/9999", headers=auth_headers).status_code == 404


@pytest.mark.unit
def test_update_deal(client, auth_headers):
    deal = _create(client, auth_headers)
    response = client.put(f"/deals/{deal['id']}", json={"round": "Series B"}, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["round"] == "Series B"


@pytest.mark.unit
def test_delete_deal(client, auth_headers):
    deal = _create(client, auth_headers)
    assert client.delete(f"/deals/{deal['id']}", headers=auth_headers).status_code in (200, 204)
    assert client.get(f"/deals/{deal['id']}", headers=auth_headers).status_code == 404


@pytest.mark.unit
def test_move_stage_is_logged_as_activity(client, auth_headers):
    deal = _create(client, auth_headers)
    response = client.post(f"/deals/{deal['id']}/move", json={"stage": "Diligence"}, headers=auth_headers)
    assert response.status_code == 200
    assert client.get(f"/deals/{deal['id']}", headers=auth_headers).json()["stage"] == "Diligence"

    activities = client.get(f"/deals/{deal['id']}/activities", headers=auth_headers)
    assert activities.status_code == 200
    assert any(a.get("new_value") == "Diligence" for a in activities.json())


@pytest.mark.unit
def test_pipeline_summary_counts_by_stage(client, auth_headers):
    _create(client, auth_headers, name="A")
    _create(client, auth_headers, name="B")
    moved = _create(client, auth_headers, name="C")
    client.post(f"/deals/{moved['id']}/move", json={"stage": "IC"}, headers=auth_headers)

    summary = client.get("/deals/stats/pipeline-summary", headers=auth_headers).json()
    assert summary["Sourced"] == 2
    assert summary["IC"] == 1


@pytest.mark.unit
def test_ic_memo_versions(client, auth_headers):
    deal = _create(client, auth_headers)
    first = client.post(f"/deals/{deal['id']}/memos", json={"summary": "v1"}, headers=auth_headers)
    assert first.status_code == 201
    second = client.post(f"/deals/{deal['id']}/memos", json={"summary": "v2"}, headers=auth_headers)
    assert second.status_code == 201

    latest = client.get(f"/deals/{deal['id']}/memos", headers=auth_headers).json()
    assert latest["summary"] == "v2"
    assert latest["current_version"] == 2
    history = client.get(f"/deals/{deal['id']}/memos/versions", headers=auth_headers)
    assert history.status_code == 200
    assert history.json()["total_versions"] == 2

    first_version = client.get(f"/deals/{deal['id']}/memos/versions/1", headers=auth_headers)
    assert first_version.status_code == 200
    assert "v1" in first_version.text


@pytest.mark.unit
def test_user_management_is_admin_only(client, auth_headers, admin_headers):
    assert client.get("/users", headers=auth_headers).status_code == 403
    response = client.get("/users", headers=admin_headers)
    assert response.status_code == 200
    assert any(u["email"] == "admin@default.com" for u in response.json())
