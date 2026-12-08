"""Trained prediction surfaces and grounded explanations."""

from __future__ import annotations


def test_prediction_surface_covers_the_grid(client):
    response = client.get("/api/v1/predictions/surface", params={"target": "waterlogging"})
    assert response.status_code == 200
    body = response.json()
    assert body["target"] == "waterlogging"
    assert body["summary"]["totalCells"] == 1887
    assert len(body["cells"]) == 1887
    assert set(body["summary"]["counts"]) == {"low", "moderate", "high", "critical"}
    assert body["model"]["trained"] is True
    assert body["model"]["validated"] is False


def test_all_three_targets_are_available(client):
    for target in ("waterlogging", "road_damage", "contamination"):
        response = client.get("/api/v1/predictions/surface", params={"target": target})
        assert response.status_code == 200
        body = response.json()
        assert body["target"] == target
        assert 0 <= body["summary"]["meanProbability"] <= 1
        assert body["metrics"]["test"]["rocAuc"] >= 0
        assert set(body["bands"]) == {"critical", "high", "moderate"}
        counts = body["summary"]["counts"]
        assert sum(counts.values()) == body["summary"]["totalCells"]
        # Relative bands must actually produce cells in each bucket.
        assert all(counts[level] > 0 for level in counts)


def test_probabilities_are_calibrated_to_prevalence(client):
    for target in ("waterlogging", "road_damage", "contamination"):
        body = client.get(
            "/api/v1/predictions/surface", params={"target": target}
        ).json()
        prevalence = body["summary"]["prevalence"]
        mean = body["summary"]["meanProbability"]
        # Balanced weights inflate the raw scores; the prior correction must
        # bring the mean back close to the simulated prevalence.
        assert abs(mean - prevalence) < 0.05


def test_prediction_cell_has_factors(client):
    response = client.get("/api/v1/predictions/cells/I0001")
    assert response.status_code == 200
    body = response.json()
    assert body["cellId"] == "I0001"
    assert body["title"] == "Waterlogging"
    assert 1 <= len(body["factors"]) <= 5
    assert 0.98 <= sum(item["contribution"] for item in body["factors"]) <= 1.02


def test_prediction_models_reports_metrics(client):
    response = client.get("/api/v1/predictions/models")
    assert response.status_code == 200
    body = response.json()
    assert body["modelCard"]["trained"] is True
    assert set(body["coefficients"]) == {"waterlogging", "road_damage", "contamination"}
    for item in body["coefficients"].values():
        assert item["metrics"]["test"]["n"] > 0
        assert item["positives"] > 0


def test_unknown_prediction_cell_returns_404(client):
    response = client.get("/api/v1/predictions/cells/nope")
    assert response.status_code == 404


def test_explanation_falls_back_without_a_key(client):
    response = client.post(
        "/api/v1/assistant/explain",
        json={"cellId": "I0001", "target": "waterlogging"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["provider"] == "rule_based"
    assert body["text"]
    assert "simulated" in body["text"].lower()
    assert body["error"]


def test_contamination_explanation_states_the_proxy(client):
    response = client.post(
        "/api/v1/assistant/explain",
        json={"cellId": "I0001", "target": "contamination"},
    )
    assert response.status_code == 200
    body = response.json()
    assert "weak proxy" in body["text"].lower()
    assert "water-quality" in body["text"].lower()
