"""Reusable run-state helpers for notebook-based oracle workflows."""

from __future__ import annotations

import json
import shutil
from dataclasses import dataclass
from pathlib import Path

import pandas as pd


@dataclass(frozen=True)
class RunPaths:
    """Canonical local file layout for one notebook run."""

    run_dir: Path
    config: Path
    run_summary: Path
    initial_candidates: Path
    bo_observations: Path
    random_baseline_observations: Path
    final_design_csv: Path
    final_design_json: Path


def sanitize_run_label(label: str) -> str:
    """Make a run label safe for filesystem paths."""

    return label.strip().replace(" ", "_")


def build_run_paths(project_root: Path, run_label: str, base_folder: str = "runs") -> RunPaths:
    """Return the standard run paths for a notebook workflow."""

    safe_label = sanitize_run_label(run_label)
    run_dir = project_root / "notebooks" / base_folder / safe_label
    run_dir.mkdir(parents=True, exist_ok=True)
    return RunPaths(
        run_dir=run_dir,
        config=run_dir / "bo_config.json",
        run_summary=run_dir / "run_summary.json",
        initial_candidates=run_dir / "initial_candidates.csv",
        bo_observations=run_dir / "bo_observations.csv",
        random_baseline_observations=run_dir / "random_baseline_observations.csv",
        final_design_csv=run_dir / "final_design.csv",
        final_design_json=run_dir / "final_design.json",
    )


def read_json_if_exists(path: Path):
    """Return JSON payload if the file exists."""

    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return None


def write_json(path: Path, payload: dict) -> None:
    """Write a JSON file with stable indentation."""

    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def load_table_if_exists(path: Path) -> pd.DataFrame | None:
    """Load a CSV file if present."""

    if path.exists():
        return pd.read_csv(path)
    return None


def save_table(path: Path, frame: pd.DataFrame | None) -> None:
    """Persist a non-empty dataframe as CSV."""

    if frame is not None and not frame.empty:
        frame.to_csv(path, index=False)


def latest_remaining_budget(frame: pd.DataFrame | None) -> int | None:
    """Return the most recent backend-reported remaining budget from a result table."""

    if frame is None or frame.empty or "remaining_budget" not in frame.columns:
        return None
    series = frame["remaining_budget"].dropna()
    if series.empty:
        return None
    return int(series.iloc[-1])


def seed_run_from_previous_run(current_paths: RunPaths, previous_paths: RunPaths) -> list[Path]:
    """Copy prior local run artifacts into a new run directory for warm starting."""

    copied_paths: list[Path] = []
    source_targets = [
        (previous_paths.initial_candidates, current_paths.initial_candidates),
        (previous_paths.bo_observations, current_paths.bo_observations),
        (previous_paths.random_baseline_observations, current_paths.random_baseline_observations),
    ]
    for source_path, destination_path in source_targets:
        if source_path.exists() and not destination_path.exists():
            destination_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source_path, destination_path)
            copied_paths.append(destination_path)
    return copied_paths
