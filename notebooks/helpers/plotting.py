"""Notebook plotting helpers for BO convergence and search comparisons."""

from __future__ import annotations

import numpy as np
from matplotlib import pyplot as plt
from matplotlib.figure import Figure


def plot_convergence(
    objective_values: np.ndarray | list[float],
    title: str = "Best Value Over Queries",
) -> Figure:
    """Plot the running best objective value over query count."""

    values = np.asarray(objective_values, dtype=float)
    running_best = np.maximum.accumulate(values)
    x_values = np.arange(1, len(values) + 1)

    figure, axis = plt.subplots(figsize=(7, 4))
    axis.plot(x_values, values, marker="o", alpha=0.45, label="Observed value")
    axis.plot(x_values, running_best, linewidth=2.2, label="Best so far")
    axis.set_xlabel("Query number")
    axis.set_ylabel("CriticalEfficiency")
    axis.set_title(title)
    axis.grid(alpha=0.25)
    axis.legend()
    figure.tight_layout()
    return figure


def plot_bo_vs_random_search(
    bo_values: np.ndarray | list[float],
    random_values: np.ndarray | list[float],
    title: str = "BO vs Random Search",
) -> Figure:
    """Compare running-best performance for BO and random search."""

    bo_array = np.asarray(bo_values, dtype=float)
    random_array = np.asarray(random_values, dtype=float)
    x_bo = np.arange(1, len(bo_array) + 1)
    x_random = np.arange(1, len(random_array) + 1)

    figure, axis = plt.subplots(figsize=(7, 4))
    axis.plot(x_bo, np.maximum.accumulate(bo_array), linewidth=2.2, label="Bayesian optimization")
    axis.plot(x_random, np.maximum.accumulate(random_array), linewidth=2.2, label="Random search")
    axis.set_xlabel("Query number")
    axis.set_ylabel("Best CriticalEfficiency so far")
    axis.set_title(title)
    axis.grid(alpha=0.25)
    axis.legend()
    figure.tight_layout()
    return figure
