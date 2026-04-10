"""Design-space helpers for notebook BO experiments."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

FEATURE_COLUMNS = [
    "TargetHeight",
    "WallThickness",
    "AveragePerimeter",
    "WallAngle",
    "x1",
    "x2",
    "x3",
    "x4",
    "x5",
    "x6",
    "x7",
    "x8",
]

DEFAULT_METADATA_PATH = (
    Path(__file__).resolve().parents[2] / "models" / "artifacts" / "improved_surrogates" / "oracle_model_metadata.json"
)


@dataclass(frozen=True)
class ParameterBounds:
    """Inclusive numeric bounds for one geometry variable."""

    minimum: float
    maximum: float


@dataclass(frozen=True)
class DesignSpace:
    """Ordered notebook design-space definition for oracle queries."""

    feature_columns: list[str]
    bounds: dict[str, ParameterBounds]

    def to_bounds_frame(self) -> pd.DataFrame:
        """Return the design-space bounds in feature order."""

        return pd.DataFrame(
            {
                "feature": self.feature_columns,
                "minimum": [self.bounds[name].minimum for name in self.feature_columns],
                "maximum": [self.bounds[name].maximum for name in self.feature_columns],
            }
        )

    def format_candidate(self, values: dict[str, float]) -> dict[str, float]:
        """Return one candidate with exact feature order and float values."""

        return {name: float(values[name]) for name in self.feature_columns}


def load_design_space(metadata_path: Path | str | None = None) -> DesignSpace:
    """Load the approved feature order and bounds from oracle metadata."""

    resolved_path = Path(metadata_path) if metadata_path is not None else DEFAULT_METADATA_PATH
    payload = json.loads(resolved_path.read_text(encoding="utf-8"))

    feature_columns = [str(name) for name in payload["feature_columns"]]
    if feature_columns != FEATURE_COLUMNS:
        raise ValueError("Oracle metadata feature order does not match the approved notebook design space.")

    bounds = {
        name: ParameterBounds(
            minimum=float(payload["bounds"][name]["minimum"]),
            maximum=float(payload["bounds"][name]["maximum"]),
        )
        for name in feature_columns
    }
    return DesignSpace(feature_columns=feature_columns, bounds=bounds)


def sample_candidates(
    design_space: DesignSpace,
    n_candidates: int,
    random_seed: int | None = None,
) -> pd.DataFrame:
    """Sample candidate geometries uniformly inside the approved bounds."""

    if n_candidates <= 0:
        raise ValueError("n_candidates must be a positive integer.")

    rng = np.random.default_rng(random_seed)
    data = {
        name: rng.uniform(bounds.minimum, bounds.maximum, size=n_candidates)
        for name, bounds in design_space.bounds.items()
    }
    return pd.DataFrame(data, columns=design_space.feature_columns)


def validate_candidate_frame(frame: pd.DataFrame, design_space: DesignSpace) -> None:
    """Validate that a candidate frame matches the approved features and bounds."""

    missing = [name for name in design_space.feature_columns if name not in frame.columns]
    if missing:
        raise ValueError(f"Candidate frame is missing required geometry columns: {missing}")

    for name in design_space.feature_columns:
        bounds = design_space.bounds[name]
        lower_mask = frame[name] < bounds.minimum
        upper_mask = frame[name] > bounds.maximum
        if bool(lower_mask.any()) or bool(upper_mask.any()):
            raise ValueError(
                f"Column '{name}' contains values outside the approved range "
                f"[{bounds.minimum}, {bounds.maximum}]."
            )


def clip_to_bounds(frame: pd.DataFrame, design_space: DesignSpace) -> pd.DataFrame:
    """Return a copy of the candidate frame clipped to approved bounds."""

    clipped = frame.loc[:, design_space.feature_columns].copy()
    for name in design_space.feature_columns:
        bounds = design_space.bounds[name]
        clipped[name] = clipped[name].clip(lower=bounds.minimum, upper=bounds.maximum)
    return clipped
