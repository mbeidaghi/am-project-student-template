"""Acquisition-function helpers for notebook BO experiments."""

from __future__ import annotations

import math

import numpy as np

ALLOWED_ACQUISITIONS = ("ucb", "ei", "pi")
_SQRT_2PI = math.sqrt(2.0 * math.pi)


def list_supported_acquisitions() -> tuple[str, ...]:
    """Return the explicit list of supported acquisition names."""

    return ALLOWED_ACQUISITIONS


def compute_acquisition_scores(
    acquisition_name: str,
    mean: np.ndarray,
    std: np.ndarray | None,
    best_observed: float,
    beta: float = 2.0,
    xi: float = 0.01,
) -> np.ndarray:
    """Compute one supported acquisition score for a maximization problem."""

    if acquisition_name not in ALLOWED_ACQUISITIONS:
        raise ValueError(f"Unsupported acquisition '{acquisition_name}'. Allowed values: {ALLOWED_ACQUISITIONS}.")
    if std is None:
        raise ValueError(f"Acquisition '{acquisition_name}' requires uncertainty or proxy-confidence values.")

    mean_array = np.asarray(mean, dtype=float)
    std_array = np.asarray(std, dtype=float)

    if acquisition_name == "ucb":
        return mean_array + beta * std_array

    improvement = mean_array - float(best_observed) - xi
    safe_std = np.where(std_array > 0.0, std_array, 1.0)
    z_score = improvement / safe_std

    if acquisition_name == "ei":
        cdf = _standard_normal_cdf(z_score)
        pdf = _standard_normal_pdf(z_score)
        expected_improvement = improvement * cdf + std_array * pdf
        return np.where(std_array > 0.0, expected_improvement, np.maximum(improvement, 0.0))

    probability_improvement = _standard_normal_cdf(z_score)
    return np.where(std_array > 0.0, probability_improvement, (improvement > 0.0).astype(float))


def rank_candidates(scores: np.ndarray, descending: bool = True) -> np.ndarray:
    """Return candidate indices sorted by acquisition score."""

    order = np.argsort(np.asarray(scores, dtype=float))
    if descending:
        order = order[::-1]
    return order


def _standard_normal_pdf(values: np.ndarray) -> np.ndarray:
    """Return the standard normal probability density function."""

    values = np.asarray(values, dtype=float)
    return np.exp(-0.5 * np.square(values)) / _SQRT_2PI


def _standard_normal_cdf(values: np.ndarray) -> np.ndarray:
    """Return the standard normal cumulative density function."""

    values = np.asarray(values, dtype=float)
    erf_values = np.vectorize(math.erf)(values / math.sqrt(2.0))
    return 0.5 * (1.0 + erf_values)
