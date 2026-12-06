import pytest
from fastapi.testclient import TestClient

from app import database as db
from app.main import app
from app.routes import predict as predict_routes


@pytest.fixture()
def client(tmp_path, monkeypatch):
    test_db = tmp_path / "test_healthtrack.db"
    db.init_db(test_db)

    monkeypatch.setattr(
        predict_routes,
        "save_result",
        lambda symptoms, predictions: db.save_result(symptoms, predictions, db_path=test_db),
    )
    monkeypatch.setattr(
        predict_routes,
        "list_results",
        lambda: db.list_results(db_path=test_db),
    )
    monkeypatch.setattr(
        predict_routes,
        "delete_result",
        lambda result_id: db.delete_result(result_id, db_path=test_db),
    )

    with TestClient(app) as test_client:
        yield test_client


def test_health_and_symptoms_endpoints(client):
    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json() == {"status": "ok"}

    symptoms = client.get("/api/symptoms")
    assert symptoms.status_code == 200
    data = symptoms.json()
    assert isinstance(data, list) and len(data) > 20


def test_empty_symptoms_returns_exact_required_error(client):
    resp = client.post("/api/predict", json={"symptoms": []})
    assert resp.status_code == 422
    assert resp.json()["detail"] == "Please enter at least one symptom"


def test_whitespace_and_html_only_symptoms_rejected(client):
    resp = client.post("/api/predict", json={"symptoms": ["   ", "<script></script>"]})
    assert resp.status_code == 422
    assert resp.json()["detail"] == "Please enter at least one symptom"


def test_predict_valid_symptoms_returns_top_3_and_sanitizes_html(client):
    resp = client.post(
        "/api/predict",
        json={"symptoms": ["<b>sneezing</b>", "itchy eyes", "runny nose"]},
    )
    assert resp.status_code == 200
    body = resp.json()

    assert body["symptoms"] == ["sneezing", "itchy eyes", "runny nose"]
    assert len(body["predictions"]) >= 3
    assert body["predictions"][0]["condition"] == "Allergic Rhinitis"
    assert body["low_input_hint"] is None
    assert "NOT medical advice" in body["disclaimer"]


def test_single_symptom_includes_accuracy_hint(client):
    resp = client.post("/api/predict", json={"symptoms": ["fatigue"]})
    assert resp.status_code == 200
    body = resp.json()

    assert len(body["predictions"]) >= 3
    assert body["low_input_hint"] is not None


def test_gibberish_input_returns_exact_fallback_error(client):
    resp = client.post("/api/predict", json={"symptoms": ["zxqvbnm", "qwertyuiop"]})
    assert resp.status_code == 422
    assert resp.json()["detail"] == "Unable to predict conditions at this time"


def test_too_many_symptoms_rejected(client):
    payload = {"symptoms": [f"symptom {i}" for i in range(25)]}
    resp = client.post("/api/predict", json=payload)
    assert resp.status_code == 422


def test_save_list_and_delete_results_flow(client):
    pred_resp = client.post(
        "/api/predict",
        json={"symptoms": ["headache", "light sensitivity", "nausea"]},
    )
    assert pred_resp.status_code == 200
    pred_data = pred_resp.json()

    save_resp = client.post(
        "/api/results",
        json={
            "symptoms": pred_data["symptoms"],
            "predictions": pred_data["predictions"],
        },
    )
    assert save_resp.status_code == 201
    saved = save_resp.json()
    assert saved["id"] >= 1
    assert saved["predictions"][0]["condition"] == "Migraine"

    list_resp = client.get("/api/results")
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 1

    del_resp = client.delete(f"/api/results/{saved['id']}")
    assert del_resp.status_code == 204

    del_again = client.delete(f"/api/results/{saved['id']}")
    assert del_again.status_code == 404