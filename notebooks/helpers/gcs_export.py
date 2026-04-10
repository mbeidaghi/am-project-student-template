"""Helpers for converting saved oracle designs into ``gcs`` parameters."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Any

import pandas as pd

GEOMETRY_COLUMNS = [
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

MASS_COLUMN_CANDIDATES = ("mass", "target_mass", "TargetMass", "RecordedMass")
DEFAULT_PLA_DENSITY_G_PER_MM3 = 0.0012
FITTED_TARGET_MASS_INTERCEPT_G = 0.0006913642560593125
FITTED_TARGET_MASS_DENSITY_G_PER_MM3 = 0.001199730538642666


@dataclass(frozen=True)
class GCSParameters:
    """Parameter bundle expected by the external ``gcs`` library."""

    c4_base: float
    c8_base: float
    c4_top: float
    c8_top: float
    twist_linear: float
    twist_amplitude: float
    twist_cycles: float
    perimeter_ratio: float
    height: float
    mass: float
    thickness: float


def load_design_record(path: str | Path, row_index: int = 0) -> dict[str, Any]:
    """Load one design record from a JSON or CSV export."""

    input_path = Path(path)
    suffix = input_path.suffix.lower()

    if suffix == ".json":
        data = json.loads(input_path.read_text(encoding="utf-8"))
        if isinstance(data, list):
            if row_index < 0 or row_index >= len(data):
                raise IndexError(f"row_index={row_index} is outside the JSON record range.")
            record = data[row_index]
        elif isinstance(data, dict):
            if row_index != 0:
                raise IndexError("JSON object inputs only support row_index=0.")
            record = data
        else:
            raise ValueError("JSON input must contain either a dict or a list of dicts.")
        return dict(record)

    if suffix == ".csv":
        frame = pd.read_csv(input_path)
        if row_index < 0 or row_index >= len(frame):
            raise IndexError(f"row_index={row_index} is outside the CSV row range.")
        return frame.iloc[row_index].to_dict()

    raise ValueError(
        f"Unsupported input file '{input_path}'. Use a .json or .csv design export."
    )


def resolve_mass(record: dict[str, Any], explicit_mass: float | None = None) -> float:
    """Resolve mass from either an explicit override or a supported input column."""

    if explicit_mass is not None:
        return float(explicit_mass)

    for column in MASS_COLUMN_CANDIDATES:
        value = record.get(column)
        if value is not None and pd.notna(value):
            return float(value)

    raise ValueError(
        "Mass is required for STL export but was not found in the design file. "
        "Pass it explicitly with --mass or add one of these fields to the file: "
        f"{', '.join(MASS_COLUMN_CANDIDATES)}."
    )


def estimate_shell_volume_mm3(record: dict[str, Any]) -> float:
    """Estimate thin-shell material volume from the campaign geometry variables.

    This proxy treats the shell as having wall area approximately equal to
    ``AveragePerimeter * TargetHeight`` and multiplies by wall thickness.
    In the source campaign data, this proxy aligns extremely closely with
    the target mass definition.
    """

    return (
        float(record["AveragePerimeter"])
        * float(record["TargetHeight"])
        * float(record["WallThickness"])
    )


def estimate_mass_from_geometry(
    record: dict[str, Any],
    *,
    density_g_per_mm3: float = DEFAULT_PLA_DENSITY_G_PER_MM3,
    intercept_g: float = 0.0,
) -> float:
    """Estimate mass from shell volume and PLA density.

    The default density ``0.0012 g/mm^3`` corresponds to ``1.2 g/cm^3``.
    """

    return intercept_g + density_g_per_mm3 * estimate_shell_volume_mm3(record)


def estimate_target_mass_from_campaign_fit(record: dict[str, Any]) -> float:
    """Estimate target mass using the fitted relationship from the campaign data."""

    return estimate_mass_from_geometry(
        record,
        density_g_per_mm3=FITTED_TARGET_MASS_DENSITY_G_PER_MM3,
        intercept_g=FITTED_TARGET_MASS_INTERCEPT_G,
    )


def compute_perimeter_ratio(average_perimeter: float, perimeter_difference: float) -> float:
    """Convert average perimeter and top-bottom difference into a top/base ratio."""

    base_perimeter = float(average_perimeter) - float(perimeter_difference) / 2.0
    top_perimeter = float(average_perimeter) + float(perimeter_difference) / 2.0
    if base_perimeter <= 0.0:
        raise ValueError(
            "Computed base perimeter is non-positive. Check AveragePerimeter and x1."
        )
    return top_perimeter / base_perimeter


def is_exportable_under_current_mapping(record: dict[str, Any]) -> bool:
    """Return whether the current GCS perimeter mapping is physically valid.

    Under the current assumption,

    - ``base_perimeter = AveragePerimeter - x1 / 2``
    - ``top_perimeter = AveragePerimeter + x1 / 2``

    The export mapping is considered valid only when the reconstructed base
    perimeter remains positive.
    """

    average_perimeter = float(record["AveragePerimeter"])
    perimeter_difference = float(record["x1"])
    base_perimeter = average_perimeter - perimeter_difference / 2.0
    return base_perimeter > 0.0


def compute_twist_cycles(height: float, wavelength_density: float) -> float:
    """Convert the campaign ``x8`` value into the cycle count expected by ``gcs``."""

    return float(height) * float(wavelength_density)


def map_design_to_gcs_parameters(
    record: dict[str, Any],
    *,
    explicit_mass: float | None = None,
    estimate_mass: bool = False,
) -> GCSParameters:
    """Map one saved oracle design into the parameterization used by ``gcs``.

    Assumptions:
    - ``x1`` is the top-minus-bottom perimeter difference.
    - ``AveragePerimeter`` is the midpoint perimeter, so top/base perimeters are
      reconstructed by adding/subtracting half of ``x1``.
    - ``x8`` stores cycles-per-mm, so ``twist_cycles = x8 * TargetHeight``.
    - ``mass`` is not part of the oracle feature set and therefore must be supplied
      explicitly, estimated from geometry, or present in the input file.
    """

    missing_columns = [column for column in GEOMETRY_COLUMNS if column not in record]
    if missing_columns:
        raise ValueError(
            f"Design record is missing required geometry fields: {missing_columns}."
        )

    height = float(record["TargetHeight"])
    thickness = float(record["WallThickness"])
    average_perimeter = float(record["AveragePerimeter"])
    perimeter_difference = float(record["x1"])

    if explicit_mass is not None:
        mass = float(explicit_mass)
    elif estimate_mass:
        mass = estimate_target_mass_from_campaign_fit(record)
    else:
        mass = resolve_mass(record, explicit_mass=None)

    return GCSParameters(
        c4_base=float(record["x2"]),
        c8_base=float(record["x4"]),
        c4_top=float(record["x3"]),
        c8_top=float(record["x5"]),
        twist_linear=float(record["x6"]),
        twist_amplitude=float(record["x7"]),
        twist_cycles=compute_twist_cycles(height=height, wavelength_density=float(record["x8"])),
        perimeter_ratio=compute_perimeter_ratio(
            average_perimeter=average_perimeter,
            perimeter_difference=perimeter_difference,
        ),
        height=height,
        mass=mass,
        thickness=thickness,
    )


def gcs_parameters_to_dict(parameters: GCSParameters) -> dict[str, float]:
    """Return a JSON-serializable representation of the mapped ``gcs`` parameters."""

    return asdict(parameters)


def create_gcs_shape(parameters: GCSParameters) -> Any:
    """Instantiate a ``gcs.GCS`` shape lazily so the helper stays importable without it."""

    try:
        import gcs
    except Exception as exc:  # pragma: no cover - optional runtime dependency.
        raise RuntimeError(
            "The `gcs-shape` package is not installed. Install it with "
            "`python -m pip install gcs-shape` before exporting STL files."
        ) from exc

    return gcs.GCS(**gcs_parameters_to_dict(parameters))


def save_gcs_mesh(shape: Any, output_path: str | Path) -> None:
    """Persist a ``gcs`` shape to STL."""

    try:
        import gcs
    except Exception as exc:  # pragma: no cover - optional runtime dependency.
        raise RuntimeError(
            "The `gcs-shape` package is not installed. Install it with "
            "`python -m pip install gcs-shape` before exporting STL files."
        ) from exc

    gcs.io.save_mesh(file=str(output_path), shape=shape)
