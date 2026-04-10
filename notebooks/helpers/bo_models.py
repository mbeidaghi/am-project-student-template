"""Notebook BO model helpers for a small, explicit set of surrogate choices."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesRegressor, RandomForestRegressor
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import ConstantKernel, Matern, WhiteKernel
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


ALLOWED_SURROGATE_MODELS = ("gaussian_process", "random_forest", "extra_trees")


@dataclass
class NotebookSurrogateModel:
    """Notebook-friendly fitted surrogate wrapper."""

    model_name: str
    estimator: object
    uncertainty_kind: str

    def predict(self, features: pd.DataFrame) -> np.ndarray:
        """Return mean predictions for the provided feature frame."""

        return np.asarray(self.estimator.predict(features), dtype=float)

    def predict_with_uncertainty(self, features: pd.DataFrame) -> tuple[np.ndarray, np.ndarray | None]:
        """Return mean predictions and optional uncertainty/proxy values."""

        if self.model_name == "gaussian_process":
            mean, std = self.estimator.predict(features, return_std=True)
            return np.asarray(mean, dtype=float), np.asarray(std, dtype=float)

        mean = self.predict(features)
        if self.model_name in {"random_forest", "extra_trees"}:
            feature_array = features.to_numpy()
            per_tree = np.vstack([tree.predict(feature_array) for tree in self.estimator.estimators_])
            return mean, per_tree.std(axis=0, ddof=0)

        return mean, None


def list_supported_surrogate_models() -> tuple[str, ...]:
    """Return the explicit list of allowed surrogate model names."""

    return ALLOWED_SURROGATE_MODELS


def fit_surrogate_model(
    model_name: str,
    features: pd.DataFrame,
    target: pd.Series | np.ndarray,
    random_seed: int = 42,
) -> NotebookSurrogateModel:
    """Fit one allowed surrogate model for notebook BO experiments."""

    if model_name not in ALLOWED_SURROGATE_MODELS:
        raise ValueError(f"Unsupported surrogate model '{model_name}'. Allowed values: {ALLOWED_SURROGATE_MODELS}.")

    estimator = _build_estimator(model_name, random_seed)
    estimator.fit(features, target)

    uncertainty_kind = {
        "gaussian_process": "posterior_std",
        "random_forest": "proxy_tree_ensemble_std",
        "extra_trees": "proxy_tree_ensemble_std",
    }[model_name]
    return NotebookSurrogateModel(
        model_name=model_name,
        estimator=estimator,
        uncertainty_kind=uncertainty_kind,
    )


def _build_estimator(model_name: str, random_seed: int) -> object:
    """Build one approved surrogate estimator."""

    if model_name == "gaussian_process":
        kernel = ConstantKernel(1.0, (1e-3, 1e3)) * Matern(nu=2.5) + WhiteKernel(noise_level=1e-5)
        return Pipeline(
            steps=[
                ("scaler", StandardScaler()),
                (
                    "regressor",
                    GaussianProcessRegressor(
                        kernel=kernel,
                        normalize_y=True,
                        random_state=random_seed,
                    ),
                ),
            ]
        )

    if model_name == "random_forest":
        return RandomForestRegressor(
            n_estimators=300,
            random_state=random_seed,
            min_samples_leaf=2,
        )

    return ExtraTreesRegressor(
        n_estimators=300,
        random_state=random_seed,
        min_samples_leaf=2,
    )
