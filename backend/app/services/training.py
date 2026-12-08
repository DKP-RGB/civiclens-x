"""Train the three CivicLens prediction heads from recorded incident data.

The bundle in ``app/data`` contains 316 *simulated* Indore incidents and a
1,887-cell 250 m grid.  This module turns incident points into cell-level
binary labels and fits a transparent, dependency-free logistic-regression
model for each prediction goal:

``waterlogging``
    Positive cells contain a waterlogging or drainage report.
``road_damage``
    Positive cells contain a pothole or road-damage report.
``contamination``
    Positive cells contain a drainage or garbage report.  This is a **weak
    proxy label**: the repository has no water-quality sampling data.

The point of the exercise is to replace hand-tuned weights with coefficients
estimated from the recorded history, while keeping the output auditable.  The
labels are simulated, so every metric in the model card describes the
simulated dataset only and must never be presented as a real Indore accuracy
claim.

Run from ``backend/``::

    .\\.venv\\Scripts\\python.exe -m app.services.training

The fitted artefacts are written to ``MODEL_DIR/predictions.json``.  The API
also trains lazily if the artefact is missing, so a fresh checkout works
without a build step.
"""

from __future__ import annotations

import json
import math
import random
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from app.core.config import get_settings
from app.geospatial.dataset import elevation_range, grid_cells, incidents, locality_map
from app.services.risk import clamp, risk_level_from_probability

MODEL_ID = "civiclens-logit-0.3"
ARTIFACT_NAME = "predictions.json"
RANDOM_SEED = 20261208
TARGETS = ("waterlogging", "road_damage", "contamination")

# How each target is derived from the recorded incident categories.
LABEL_RULES: dict[str, set[str]] = {
    "waterlogging": {"waterlogging", "drainage"},
    "road_damage": {"potholes", "road_damage"},
    # Weak proxy only.  There are no water-quality samples in the repository.
    # A water-contact incident is treated as a contamination-pressure signal.
    "contamination": {"waterlogging", "drainage", "garbage"},
}

TARGET_TITLES = {
    "waterlogging": "Waterlogging",
    "road_damage": "Road damage",
    "contamination": "Water contamination exposure",
}

LABEL_DESCRIPTIONS = {
    "waterlogging": (
        "Positive label when a 250 m cell contains a simulated waterlogging or "
        "drainage report. The label describes reported surface-water distress, "
        "not a measured flood depth."
    ),
    "road_damage": (
        "Positive label when a 250 m cell contains a simulated pothole or "
        "road-damage report. The label describes reported pavement distress, not "
        "a pavement condition survey."
    ),
    "contamination": (
        "Weak proxy label when a cell contains a simulated waterlogging, drainage "
        "or garbage report, treated as a water-contact contamination pressure "
        "signal. No water-quality sample, laboratory result or pollution "
        "measurement exists in the repository, so this head screens exposure risk "
        "and is not a contamination detector."
    ),
}


@dataclass(frozen=True)
class Feature:
    key: str
    label: str
    description: str
    value: Callable[[dict[str, Any], float, float], float]
    detail: Callable[[dict[str, Any]], str]


def _norm(value: float, low: float, high: float) -> float:
    if high <= low:
        return 0.0
    return clamp((value - low) / (high - low), 0.0, 1.0)


def _feature(raw: dict[str, Any], low: float, high: float) -> dict[str, float]:
    elevation = _norm(raw["elevation"], low, high)
    slope = clamp(raw["slope"] / 10.0, 0.0, 1.0)
    water_gap = clamp(1.0 - raw["waterDistance"] / 1500.0, 0.0, 1.0)
    return {
        "low_ground": 1.0 - elevation,
        "flat_terrain": 1.0 - slope,
        "drainage_gap": water_gap,
        "road_density": clamp(float(raw["roadDensity"]), 0.0, 1.0),
        "built_up": clamp(float(raw["impervious"]), 0.0, 1.0),
    }


FEATURES: tuple[Feature, ...] = (
    Feature(
        "low_ground",
        "Low-lying ground",
        "Normalised inverse elevation from the Copernicus DEM.",
        lambda cell, low, high: 1.0 - _norm(cell["elevation"], low, high),
        lambda cell: f"{cell['elevation']:.0f} m elevation",
    ),
    Feature(
        "flat_terrain",
        "Flat terrain",
        "Inverse slope, derived from the DEM at 250 m.",
        lambda cell, low, high: 1.0 - clamp(cell["slope"] / 10.0, 0.0, 1.0),
        lambda cell: f"{cell['slope']:.1f}° slope",
    ),
    Feature(
        "drainage_gap",
        "Drainage gap",
        "Distance to the nearest mapped OSM waterway, inverted.",
        lambda cell, low, high: clamp(1.0 - cell["waterDistance"] / 1500.0, 0.0, 1.0),
        lambda cell: f"{cell['waterDistance']} m to a mapped waterway",
    ),
    Feature(
        "road_density",
        "Road density",
        "Mapped major-road length inside the cell, normalised 0-1.",
        lambda cell, low, high: clamp(float(cell["roadDensity"]), 0.0, 1.0),
        lambda cell: f"{cell['roadDensity'] * 100:.0f}% road-density score",
    ),
    Feature(
        "built_up",
        "Built-up surface",
        "Simulated impervious/built-up proxy for the cell.",
        lambda cell, low, high: clamp(float(cell["impervious"]), 0.0, 1.0),
        lambda cell: f"{cell['impervious'] * 100:.0f}% built-up proxy",
    ),
    Feature(
        "locality_prior",
        "Locality susceptibility prior",
        "Simulated locality baseline used by the demo dataset.",
        lambda cell, low, high: clamp(
            float(
                locality_map()
                .get(cell["localityId"], {})
                .get("baseSusceptibility", 0.5)
            ),
            0.0,
            1.0,
        ),
        lambda cell: (
            f"{locality_map().get(cell['localityId'], {}).get('name', 'Indore')} "
            "locality prior"
        ),
    ),
)

FEATURE_KEYS = tuple(feature.key for feature in FEATURES)


# ---------------------------------------------------------------------------
# Geometry and labels
# ---------------------------------------------------------------------------


def _haversine_m(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    radius = 6_371_000.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lng2 - lng1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * radius * math.asin(math.sqrt(a))


def _nearest_cell(cells: list[dict[str, Any]], lng: float, lat: float) -> dict[str, Any]:
    return min(cells, key=lambda cell: _haversine_m(lat, lng, cell["lat"], cell["lng"]))


def _positive_cells(cells: list[dict[str, Any]], categories: set[str]) -> set[str]:
    positives: set[str] = set()
    for incident in incidents():
        if incident.get("category") not in categories:
            continue
        cell = _nearest_cell(cells, float(incident["lng"]), float(incident["lat"]))
        positives.add(cell["id"])
    return positives


# ---------------------------------------------------------------------------
# Pure-Python logistic regression (IRLS)
# ---------------------------------------------------------------------------


def _sigmoid(value: float) -> float:
    if value >= 0:
        z = math.exp(-value)
        return 1.0 / (1.0 + z)
    z = math.exp(value)
    return z / (1.0 + z)


def _solve(matrix: list[list[float]], vector: list[float]) -> list[float]:
    """Solve a small dense linear system with partial-pivot Gaussian elimination."""
    size = len(vector)
    aug = [matrix[row][:] + [vector[row]] for row in range(size)]
    for column in range(size):
        pivot = max(range(column, size), key=lambda row: abs(aug[row][column]))
        if abs(aug[pivot][column]) < 1e-12:
            continue
        aug[column], aug[pivot] = aug[pivot], aug[column]
        divisor = aug[column][column]
        aug[column] = [value / divisor for value in aug[column]]
        for row in range(size):
            if row == column:
                continue
            factor = aug[row][column]
            if factor == 0:
                continue
            aug[row] = [value - factor * other for value, other in zip(aug[row], aug[column])]
    return [aug[row][-1] for row in range(size)]


def _standardise(rows: list[list[float]]) -> tuple[list[list[float]], list[float], list[float]]:
    count = len(rows[0])
    means = [sum(row[j] for row in rows) / len(rows) for j in range(count)]
    scales = []
    for j in range(count):
        variance = sum((row[j] - means[j]) ** 2 for row in rows) / len(rows)
        scales.append(math.sqrt(variance) or 1.0)
    return [
        [(row[j] - means[j]) / scales[j] for j in range(count)] for row in rows
    ], means, scales


def _fit_logistic(
    rows: list[list[float]],
    labels: list[int],
    sample_weight: list[float],
    *,
    l2: float = 1.0,
    iterations: int = 40,
) -> list[float]:
    """Fit logistic regression with iteratively reweighted least squares."""
    design = [[1.0, *row] for row in rows]
    width = len(design[0])
    beta = [0.0] * width

    for _ in range(iterations):
        eta = [sum(b * x for b, x in zip(beta, row)) for row in design]
        probabilities = [_sigmoid(value) for value in eta]
        weights = [
            max(weight * p * (1.0 - p), 1e-9)
            for weight, p in zip(sample_weight, probabilities)
        ]
        # Weighted normal equations for the IRLS step:
        #   (X^T W X) beta_new = X^T W z
        gradient = [0.0] * width
        curvature = [[0.0] * width for _ in range(width)]
        for row, label, probability, weight, linear in zip(
            design, labels, probabilities, weights, eta
        ):
            pseudo = linear + (label - probability) / max(
                probability * (1.0 - probability), 1e-9
            )
            for i in range(width):
                gradient[i] += weight * row[i] * pseudo
                for j in range(width):
                    curvature[i][j] += weight * row[i] * row[j]
        for i in range(1, width):
            curvature[i][i] += l2
        updated = _solve(curvature, gradient)
        change = max(abs(a - b) for a, b in zip(updated, beta))
        beta = updated
        if change < 1e-8:
            break
    return beta


# ---------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------


def _roc_auc(labels: list[int], scores: list[float]) -> float:
    pairs = sorted(zip(scores, labels))
    positives = sum(labels)
    negatives = len(labels) - positives
    if positives == 0 or negatives == 0:
        return 0.0
    rank_sum = 0.0
    index = 0
    while index < len(pairs):
        end = index
        while end + 1 < len(pairs) and pairs[end + 1][0] == pairs[index][0]:
            end += 1
        average_rank = (index + end) / 2.0 + 1.0
        for position in range(index, end + 1):
            if pairs[position][1] == 1:
                rank_sum += average_rank
        index = end + 1
    return (rank_sum - positives * (positives + 1) / 2.0) / (positives * negatives)


def _average_precision(labels: list[int], scores: list[float]) -> float:
    order = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
    positives = sum(labels)
    if positives == 0:
        return 0.0
    hits = 0
    precision_sum = 0.0
    for rank, index in enumerate(order, start=1):
        if labels[index] == 1:
            hits += 1
            precision_sum += hits / rank
    return precision_sum / positives


def _metrics(labels: list[int], scores: list[float], threshold: float) -> dict[str, float | int]:
    tp = sum(1 for y, p in zip(labels, scores) if y == 1 and p >= threshold)
    fp = sum(1 for y, p in zip(labels, scores) if y == 0 and p >= threshold)
    fn = sum(1 for y, p in zip(labels, scores) if y == 1 and p < threshold)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    brier = sum((p - y) ** 2 for y, p in zip(labels, scores)) / len(labels)
    log_loss = -sum(
        y * math.log(max(p, 1e-12)) + (1 - y) * math.log(max(1 - p, 1e-12))
        for y, p in zip(labels, scores)
    ) / len(labels)
    return {
        "rocAuc": round(_roc_auc(labels, scores), 4),
        "prAuc": round(_average_precision(labels, scores), 4),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "brier": round(brier, 4),
        "logLoss": round(log_loss, 4),
        "threshold": round(threshold, 2),
        "n": len(labels),
        "positives": sum(labels),
    }


# ---------------------------------------------------------------------------
# Split and train
# ---------------------------------------------------------------------------


def _stratified_split(labels: list[int]) -> tuple[list[int], list[int], list[int]]:
    rng = random.Random(RANDOM_SEED)
    train: list[int] = []
    validation: list[int] = []
    test: list[int] = []
    for value in (0, 1):
        group = [index for index, label in enumerate(labels) if label == value]
        rng.shuffle(group)
        n = len(group)
        n_test = max(1, round(n * 0.15)) if n >= 3 else 0
        n_validation = max(1, round(n * 0.15)) if n >= 3 else 0
        test.extend(group[:n_test])
        validation.extend(group[n_test : n_test + n_validation])
        train.extend(group[n_test + n_validation :])
    train.sort()
    validation.sort()
    test.sort()
    return train, validation, test


def _predict(beta: list[float], row: list[float]) -> float:
    return _sigmoid(beta[0] + sum(b * x for b, x in zip(beta[1:], row)))


def _quantile(values: list[float], q: float) -> float:
    ordered = sorted(values)
    position = q * (len(ordered) - 1)
    lower = int(math.floor(position))
    upper = min(lower + 1, len(ordered) - 1)
    weight = position - lower
    return ordered[lower] * (1.0 - weight) + ordered[upper] * weight


def _best_threshold(labels: list[int], scores: list[float]) -> float:
    """Pick the F1-maximising cut on the validation split."""
    if not any(labels):
        return 0.5
    candidates = sorted({round(score, 3) for score in scores})
    candidates = [value for value in candidates if 0.0 < value < 1.0]
    best, best_f1 = 0.5, -1.0
    for threshold in candidates:
        tp = sum(1 for y, p in zip(labels, scores) if y == 1 and p >= threshold)
        fp = sum(1 for y, p in zip(labels, scores) if y == 0 and p >= threshold)
        fn = sum(1 for y, p in zip(labels, scores) if y == 1 and p < threshold)
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        if f1 > best_f1:
            best, best_f1 = threshold, f1
    return best


def _train_target(
    target: str,
    cells: list[dict[str, Any]],
    positives: set[str],
    low: float,
    high: float,
) -> dict[str, Any]:
    rows_raw = [[feature.value(cell, low, high) for feature in FEATURES] for cell in cells]
    labels = [1 if cell["id"] in positives else 0 for cell in cells]
    train_idx, validation_idx, test_idx = _stratified_split(labels)

    train_rows = [rows_raw[index] for index in train_idx]
    standardised, means, scales = _standardise(train_rows)

    def transform(indices: list[int]) -> list[list[float]]:
        return [
            [(rows_raw[index][j] - means[j]) / scales[j] for j in range(len(FEATURES))]
            for index in indices
        ]

    train_x = standardised
    train_y = [labels[index] for index in train_idx]
    positives_train = sum(train_y)
    negatives_train = len(train_y) - positives_train
    pos_weight = min(20.0, negatives_train / max(1, positives_train))

    beta = _fit_logistic(
        train_x,
        train_y,
        [pos_weight if label == 1 else 1.0 for label in train_y],
    )

    # Balanced class weights inflate the raw probabilities: the fitted mean is
    # pulled towards 0.5 even when the true prevalence is far lower. A single
    # intercept shift (prior correction) maps the mean back onto the observed
    # prevalence. It is monotone, so ROC-AUC and PR-AUC are unchanged while the
    # displayed percentages and the fixed risk thresholds become meaningful.
    train_mean = sum(_predict(beta, row) for row in train_x) / len(train_x)
    target_rate = positives_train / len(train_y)
    shift = math.log(target_rate / (1.0 - target_rate)) - math.log(
        train_mean / (1.0 - train_mean)
    )
    beta[0] += shift

    def scores(indices: list[int]) -> list[float]:
        return [_predict(beta, row) for row in transform(indices)]

    validation_scores = scores(validation_idx)
    validation_labels = [labels[index] for index in validation_idx]
    test_scores = scores(test_idx)
    test_labels = [labels[index] for index in test_idx]

    threshold = _best_threshold(validation_labels, validation_scores)
    metrics = {
        "validation": _metrics(validation_labels, validation_scores, threshold),
        "test": _metrics(test_labels, test_scores, threshold),
    }

    # Relative bands: the map ranks cells against the rest of Indore rather
    # than pretending a 0.1 probability is "low risk but 0.3 is high". Cut
    # points are percentiles of all 1,887 calibrated scores for this head.
    all_scores = [
        _predict(beta, [(row[j] - means[j]) / scales[j] for j in range(len(FEATURES))])
        for row in rows_raw
    ]
    bands = {
        "critical": round(_quantile(all_scores, 0.97), 4),
        "high": round(_quantile(all_scores, 0.85), 4),
        "moderate": round(_quantile(all_scores, 0.60), 4),
    }
    return {
        "target": target,
        "title": TARGET_TITLES[target],
        "labelDefinition": LABEL_DESCRIPTIONS[target],
        "labelCategories": sorted(LABEL_RULES[target]),
        "positives": len(positives),
        "cells": len(cells),
        "prevalence": round(len(positives) / len(cells), 4),
        "features": [feature.key for feature in FEATURES],
        "coefficients": {
            feature.key: round(value, 4) for feature, value in zip(FEATURES, beta[1:])
        },
        "intercept": round(beta[0], 4),
        "scaler": {
            feature.key: {"mean": round(means[i], 6), "scale": round(scales[i], 6)}
            for i, feature in enumerate(FEATURES)
        },
        "calibration": {
            "method": "intercept prior correction to observed prevalence",
            "shift": round(shift, 4),
            "targetRate": round(target_rate, 4),
        },
        "bands": bands,
        "metrics": metrics,
        "trainedAt": datetime.now(timezone.utc).isoformat(),
    }


def _model_card(targets: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": MODEL_ID,
        "name": "CivicLens incident-trained logistic models",
        "kind": "trained binary classifier (L2 logistic regression, IRLS)",
        "algorithm": (
            "Standardised L2-regularised logistic regression fitted with "
            "iteratively reweighted least squares. Class imbalance is handled "
            "with balanced sample weights, then an intercept prior correction "
            "restores the observed prevalence. Risk levels are percentiles of "
            "the Indore grid (top 3% critical, next 12% high, next 25% moderate)."
        ),
        "trained": True,
        "validated": False,
        "trainedAt": datetime.now(timezone.utc).isoformat(),
        "targetCount": len(targets),
        "targets": {
            key: {
                "title": value["title"],
                "labelDefinition": value["labelDefinition"],
                "positives": value["positives"],
                "prevalence": value["prevalence"],
                "bands": value["bands"],
                "threshold": value["metrics"]["test"]["threshold"],
                "metrics": value["metrics"],
            }
            for key, value in targets.items()
        },
        "note": (
            "Labels are derived from simulated incident records. Metrics describe "
            "that simulated dataset only; they are not a claim of real Indore "
            "accuracy. Probabilities are calibrated to the simulated prevalence; "
            "risk levels are relative bands within the 1,887-cell grid. The "
            "contamination head uses a weak proxy label."
        ),
        "caveats": [
            "All incident labels are simulated; no verified municipal dataset was available.",
            "The 70/15/15 split is stratified and seeded, but the sample is small.",
            "Contamination has no water-quality samples and must be read as exposure screening.",
            "Static susceptibility only: live rainfall is not an input to these coefficients.",
            "Risk levels rank cells against each other in Indore; they are not absolute flood or pavement probabilities.",
        ],
    }


def train_all() -> dict[str, Any]:
    """Fit all three heads and return the complete artefact."""
    cells = grid_cells()
    low, high = elevation_range()
    targets = {
        target: _train_target(
            target,
            cells,
            _positive_cells(cells, LABEL_RULES[target]),
            low,
            high,
        )
        for target in TARGETS
    }
    return {
        "version": "0.3.0",
        "modelId": MODEL_ID,
        "trainedAt": datetime.now(timezone.utc).isoformat(),
        "gridCells": len(cells),
        "incidents": len(incidents()),
        "featureNames": list(FEATURE_KEYS),
        "featureLabels": {feature.key: feature.label for feature in FEATURES},
        "modelCard": _model_card(targets),
        "models": targets,
    }


def artifact_path() -> Path:
    settings = get_settings()
    directory = Path(settings.model_dir)
    if not directory.is_absolute():
        directory = Path(__file__).resolve().parents[2] / directory
    return directory / ARTIFACT_NAME


def save_artifact(artifact: dict[str, Any], path: Path | None = None) -> Path:
    destination = path or artifact_path()
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(artifact, indent=2), encoding="utf-8")
    return destination


def load_artifact(*, train_if_missing: bool = True) -> dict[str, Any]:
    path = artifact_path()
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
    artifact = train_all()
    if train_if_missing:
        save_artifact(artifact, path)
    return artifact


# ---------------------------------------------------------------------------
# Inference helpers
# ---------------------------------------------------------------------------


def _standardised_row(model: dict[str, Any], cell: dict[str, Any], low: float, high: float) -> list[float]:
    scaler = model["scaler"]
    return [
        (feature.value(cell, low, high) - scaler[feature.key]["mean"])
        / scaler[feature.key]["scale"]
        for feature in FEATURES
    ]


def score_cell(artifact: dict[str, Any], target: str, cell: dict[str, Any]) -> float:
    model = artifact["models"][target]
    low, high = elevation_range()
    row = _standardised_row(model, cell, low, high)
    value = model["intercept"] + sum(
        model["coefficients"][feature.key] * row[index]
        for index, feature in enumerate(FEATURES)
    )
    return _sigmoid(value)


def band_level(artifact: dict[str, Any], target: str, probability: float) -> str:
    """Map a calibrated probability onto this head's relative Indore bands."""
    bands = artifact["models"][target].get("bands") or {}
    if not bands:
        return risk_level_from_probability(probability)
    if probability >= bands["critical"]:
        return "critical"
    if probability >= bands["high"]:
        return "high"
    if probability >= bands["moderate"]:
        return "moderate"
    return "low"


def cell_factors(
    artifact: dict[str, Any],
    target: str,
    cell: dict[str, Any],
) -> list[dict[str, Any]]:
    """Return signed coefficient contributions for the UI factor bars."""
    model = artifact["models"][target]
    low, high = elevation_range()
    row = _standardised_row(model, cell, low, high)
    drafts = []
    for index, feature in enumerate(FEATURES):
        contribution = model["coefficients"][feature.key] * row[index]
        drafts.append(
            {
                "key": feature.key,
                "label": feature.label,
                "detail": feature.detail(cell),
                "direction": "increases" if contribution >= 0 else "reduces",
                "value": abs(contribution),
            }
        )
    positives = sorted(
        (item for item in drafts if item["direction"] == "increases" and item["value"] > 0.01),
        key=lambda item: item["value"],
        reverse=True,
    )[:4]
    reducing = sorted(
        (item for item in drafts if item["direction"] == "reduces" and item["value"] > 0.01),
        key=lambda item: item["value"],
        reverse=True,
    )[:1]
    selected = positives + reducing
    total = sum(item["value"] for item in selected) or 1.0
    return [
        {
            "key": item["key"],
            "label": item["label"],
            "detail": item["detail"],
            "direction": item["direction"],
            "contribution": round(item["value"] / total, 3),
        }
        for item in selected
    ]


def predict_surface(
    artifact: dict[str, Any],
    target: str,
    *,
    limit_top: int = 12,
) -> dict[str, Any]:
    if target not in artifact["models"]:
        raise KeyError(target)
    model = artifact["models"][target]
    cells: list[dict[str, Any]] = []
    counts = {"low": 0, "moderate": 0, "high": 0, "critical": 0}
    total = 0.0

    for cell in grid_cells():
        probability = score_cell(artifact, target, cell)
        level = band_level(artifact, target, probability)
        counts[level] += 1
        total += probability
        completeness = float(cell.get("dataCompleteness") or 0.0)
        cells.append(
            {
                "cellId": cell["id"],
                "lng": cell["lng"],
                "lat": cell["lat"],
                "localityId": cell["localityId"],
                "probability": round(probability, 4),
                "level": level,
                "factors": cell_factors(artifact, target, cell),
                "uncertainty": round(clamp(0.08 + 0.18 * (1.0 - completeness), 0.05, 0.3), 2),
                "dataCompleteness": completeness,
            }
        )

    cells.sort(key=lambda item: item["probability"], reverse=True)
    return {
        "model": artifact["modelCard"],
        "target": target,
        "title": TARGET_TITLES[target],
        "labelDefinition": LABEL_DESCRIPTIONS[target],
        "summary": {
            "meanProbability": round(total / len(cells), 4),
            "counts": counts,
            "criticalCells": counts["critical"],
            "highCells": counts["high"],
            "totalCells": len(cells),
            "trainingPositives": model["positives"],
            "prevalence": model["prevalence"],
        },
        "metrics": model["metrics"],
        "bands": model["bands"],
        "coefficients": model["coefficients"],
        "topCells": cells[:limit_top],
        "cells": cells,
    }


def cell_context(artifact: dict[str, Any], target: str, cell_id: str) -> dict[str, Any] | None:
    """Assemble the factual context sent to the explanation model."""
    cell = next((item for item in grid_cells() if item["id"] == cell_id), None)
    if cell is None:
        return None
    probability = score_cell(artifact, target, cell)
    model = artifact["models"][target]
    return {
        "target": target,
        "title": TARGET_TITLES[target],
        "cellId": cell["id"],
        "localityId": cell["localityId"],
        "lat": cell["lat"],
        "lng": cell["lng"],
        "probability": round(probability, 4),
        "level": band_level(artifact, target, probability),
        "factors": cell_factors(artifact, target, cell),
        "elevation": cell["elevation"],
        "slope": cell["slope"],
        "waterDistance": cell["waterDistance"],
        "roadDensity": cell["roadDensity"],
        "impervious": cell["impervious"],
        "labelDefinition": LABEL_DESCRIPTIONS[target],
        "metrics": model["metrics"]["test"],
        "positives": model["positives"],
        "caveat": artifact["modelCard"]["note"],
    }


def main() -> None:
    artifact = train_all()
    path = save_artifact(artifact)
    print(f"Saved {path}")
    for target, model in artifact["models"].items():
        test = model["metrics"]["test"]
        print(
            f"{target:14s} positives={model['positives']:3d} "
            f"ROC-AUC={test['rocAuc']:.3f} PR-AUC={test['prAuc']:.3f} "
            f"F1={test['f1']:.3f} Brier={test['brier']:.3f}"
        )


if __name__ == "__main__":  # pragma: no cover - CLI entry point
    main()
