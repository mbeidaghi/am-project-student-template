"""Notebook-friendly Ax helpers for hosted oracle experiments."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd

from notebooks.helpers.design_space import DesignSpace
from notebooks.helpers.oracle_client import query_oracle

ALLOWED_AX_SURROGATES = ("botorch_modular", "saasbo")
ALLOWED_AX_ACQUISITIONS = ("default", "qei", "qnei", "qlognei", "qucb")
OBJECTIVE_NAME = "critical_efficiency"


@dataclass(frozen=True)
class AxNotebookResult:
    """Summary for one completed Ax notebook run."""

    observations: pd.DataFrame
    attached_warm_start_trials: int
    best_observation: dict[str, Any]


def list_supported_ax_surrogates() -> tuple[str, ...]:
    """Return the notebook-supported Ax surrogate strategy labels."""

    return ALLOWED_AX_SURROGATES


def list_supported_ax_acquisitions() -> tuple[str, ...]:
    """Return the notebook-supported Ax acquisition labels."""

    return ALLOWED_AX_ACQUISITIONS


def import_ax_runtime(acquisition_name: str):
    """Import Ax and optional BoTorch acquisition classes lazily."""

    try:
        from ax.service.ax_client import AxClient, ObjectiveProperties
    except Exception as exc:  # pragma: no cover - depends on optional runtime package.
        raise RuntimeError(
            "Ax is not installed. Install it with `python -m pip install ax-platform` first."
        ) from exc

    try:
        from ax.modelbridge.generation_strategy import GenerationStep, GenerationStrategy
        from ax.modelbridge.registry import Models as RegistryModels
    except Exception:  # pragma: no cover - compatibility fallback.
        from ax.generation_strategy.generation_strategy import GenerationStep, GenerationStrategy
        try:
            from ax.modelbridge.registry import Models as RegistryModels
        except Exception:
            from ax.adapter.registry import Generators as RegistryModels

    acquisition_class = None
    if acquisition_name != "default":
        try:
            from botorch.acquisition.logei import qLogNoisyExpectedImprovement
            from botorch.acquisition.monte_carlo import (
                qExpectedImprovement,
                qNoisyExpectedImprovement,
                qUpperConfidenceBound,
            )
        except Exception as exc:  # pragma: no cover
            raise RuntimeError(
                "BoTorch acquisition imports failed. Ensure `ax-platform` installed successfully."
            ) from exc

        acquisition_map = {
            "qei": qExpectedImprovement,
            "qnei": qNoisyExpectedImprovement,
            "qlognei": qLogNoisyExpectedImprovement,
            "qucb": qUpperConfidenceBound,
        }
        try:
            acquisition_class = acquisition_map[acquisition_name]
        except KeyError as exc:
            raise ValueError(
                f"Unsupported acquisition '{acquisition_name}'. "
                f"Allowed values: {ALLOWED_AX_ACQUISITIONS}."
            ) from exc

    return (
        AxClient,
        ObjectiveProperties,
        GenerationStep,
        GenerationStrategy,
        RegistryModels,
        acquisition_class,
    )


def load_warm_start_table(path: str | Path | None, design_space: DesignSpace) -> pd.DataFrame:
    """Load notebook or Ax observations for warm-starting."""

    if path is None:
        return pd.DataFrame(columns=design_space.feature_columns + [OBJECTIVE_NAME])

    frame = pd.read_csv(Path(path))
    objective_column = next(
        (
            name
            for name in ("critical_efficiency", "predicted_critical_efficiency")
            if name in frame.columns
        ),
        None,
    )
    missing = sorted(set(design_space.feature_columns).difference(frame.columns))
    if missing:
        raise ValueError(
            f"Warm-start table is missing required geometry columns: {missing}."
        )
    if objective_column is None:
        raise ValueError(
            "Warm-start table must contain either critical_efficiency or "
            "predicted_critical_efficiency."
        )

    return frame.loc[:, design_space.feature_columns + [objective_column]].rename(
        columns={objective_column: OBJECTIVE_NAME}
    )


def build_ax_client(
    *,
    design_space: DesignSpace,
    experiment_name: str,
    random_seed: int,
    num_initialization_trials: int,
    acquisition_name: str,
    surrogate_choice: str,
) -> Any:
    """Build an Ax client configured for one supported surrogate strategy."""

    if surrogate_choice not in ALLOWED_AX_SURROGATES:
        raise ValueError(
            f"Unsupported Ax surrogate '{surrogate_choice}'. Allowed values: {ALLOWED_AX_SURROGATES}."
        )

    (
        AxClient,
        ObjectiveProperties,
        GenerationStep,
        GenerationStrategy,
        registry_models,
        acquisition_class,
    ) = import_ax_runtime(acquisition_name)

    model_registry_name = {
        "botorch_modular": "BOTORCH_MODULAR",
        "saasbo": "SAASBO",
    }[surrogate_choice]
    if not hasattr(registry_models, model_registry_name):
        raise RuntimeError(
            f"The installed Ax version does not support surrogate strategy '{surrogate_choice}'."
        )

    step_parameter_name = "generator" if registry_models.__name__ == "Generators" else "model"
    kwargs_parameter_name = "generator_kwargs" if registry_models.__name__ == "Generators" else "model_kwargs"

    generator_kwargs: dict[str, Any] = {}
    if acquisition_class is not None:
        generator_kwargs["botorch_acqf_class"] = acquisition_class

    generation_strategy = GenerationStrategy(
        steps=[
            GenerationStep(
                **{
                    step_parameter_name: registry_models.SOBOL,
                    "num_trials": num_initialization_trials,
                    "min_trials_observed": max(1, min(num_initialization_trials, 3)),
                    kwargs_parameter_name: {"seed": random_seed},
                }
            ),
            GenerationStep(
                **{
                    step_parameter_name: getattr(registry_models, model_registry_name),
                    "num_trials": -1,
                    kwargs_parameter_name: generator_kwargs,
                }
            ),
        ]
    )

    client = AxClient(
        generation_strategy=generation_strategy,
        random_seed=random_seed,
        enforce_sequential_optimization=True,
        verbose_logging=True,
    )
    client.create_experiment(
        name=experiment_name,
        parameters=[
            {
                "name": name,
                "type": "range",
                "bounds": [design_space.bounds[name].minimum, design_space.bounds[name].maximum],
                "value_type": "float",
            }
            for name in design_space.feature_columns
        ],
        objectives={OBJECTIVE_NAME: ObjectiveProperties(minimize=False)},
    )
    return client


def attach_warm_start_trials(ax_client: Any, warm_start_table: pd.DataFrame, design_space: DesignSpace) -> int:
    """Attach prior observations to the current Ax experiment."""

    attached = 0
    for _, row in warm_start_table.iterrows():
        parameters = {name: float(row[name]) for name in design_space.feature_columns}
        attached_trial = ax_client.attach_trial(parameters=parameters)
        trial_index = attached_trial[1] if isinstance(attached_trial, tuple) else attached_trial
        ax_client.complete_trial(
            trial_index=trial_index,
            raw_data={OBJECTIVE_NAME: (float(row[OBJECTIVE_NAME]), 0.0)},
        )
        attached += 1
    return attached


def run_ax_optimization(
    *,
    api_base_url: str,
    team_id: str,
    api_key: str,
    design_space: DesignSpace,
    experiment_name: str,
    random_seed: int,
    num_initialization_trials: int,
    total_trials: int,
    acquisition_name: str,
    surrogate_choice: str,
    warm_start_csv: str | Path | None = None,
    include_proxy_confidence: bool = False,
    timeout_seconds: float = 30.0,
) -> AxNotebookResult:
    """Run a sequential Ax optimization against the hosted oracle."""

    warm_start_table = load_warm_start_table(warm_start_csv, design_space)
    ax_client = build_ax_client(
        design_space=design_space,
        experiment_name=experiment_name,
        random_seed=random_seed,
        num_initialization_trials=num_initialization_trials,
        acquisition_name=acquisition_name,
        surrogate_choice=surrogate_choice,
    )
    attached_trials = attach_warm_start_trials(ax_client, warm_start_table, design_space)

    local_records: list[dict[str, Any]] = []
    if not warm_start_table.empty:
        for _, row in warm_start_table.iterrows():
            local_records.append(
                {
                    **{name: float(row[name]) for name in design_space.feature_columns},
                    "trial_index": None,
                    OBJECTIVE_NAME: float(row[OBJECTIVE_NAME]),
                    "remaining_budget": None,
                    "model_name": "warm_start_observation",
                    "proxy_confidence_std": None,
                    "proxy_confidence_note": None,
                }
            )

    for _ in range(total_trials - attached_trials):
        parameters, trial_index = ax_client.get_next_trial()
        parameters = {name: float(parameters[name]) for name in design_space.feature_columns}
        prediction = query_oracle(
            api_base_url=api_base_url,
            team_id=team_id,
            api_key=api_key,
            geometry=parameters,
            include_proxy_confidence=include_proxy_confidence,
            timeout_seconds=timeout_seconds,
        )
        ax_client.complete_trial(
            trial_index=trial_index,
            raw_data={OBJECTIVE_NAME: (prediction.predicted_critical_efficiency, 0.0)},
        )
        local_records.append(
            {
                **parameters,
                "trial_index": trial_index,
                OBJECTIVE_NAME: prediction.predicted_critical_efficiency,
                "remaining_budget": prediction.remaining_budget,
                "model_name": prediction.model_name,
                "proxy_confidence_std": prediction.proxy_confidence_std,
                "proxy_confidence_note": prediction.proxy_confidence_note,
            }
        )

    observations = pd.DataFrame(local_records)
    best_observation = observations.iloc[observations[OBJECTIVE_NAME].idxmax()].to_dict()
    return AxNotebookResult(
        observations=observations,
        attached_warm_start_trials=attached_trials,
        best_observation=best_observation,
    )
