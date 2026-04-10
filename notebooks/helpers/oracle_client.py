"""Notebook-side client helpers for calling the AM BO oracle API.

This module is intentionally thin. Notebook code should use these helpers
instead of reimplementing request formatting, headers, or readable API error
handling in notebook cells.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx
import pandas as pd


class NotebookOracleClientError(Exception):
    """Base exception for notebook-side oracle client failures."""


class NotebookOracleConnectionError(NotebookOracleClientError):
    """Raised when the oracle API cannot be reached."""


class NotebookOracleRequestError(NotebookOracleClientError):
    """Raised when the oracle API returns a readable request error."""


@dataclass(frozen=True)
class OraclePrediction:
    """Parsed prediction returned from the FastAPI oracle."""

    predicted_critical_efficiency: float
    model_name: str
    remaining_budget: int | None = None
    proxy_confidence_std: float | None = None
    proxy_confidence_note: str | None = None


def query_oracle(
    api_base_url: str,
    team_id: str,
    api_key: str,
    geometry: dict[str, float],
    include_proxy_confidence: bool = False,
    timeout_seconds: float = 10.0,
) -> OraclePrediction:
    """Submit one geometry query to the FastAPI oracle."""

    try:
        response = httpx.post(
            f"{api_base_url.rstrip('/')}/predict",
            params={"include_proxy_confidence": str(include_proxy_confidence).lower()},
            json=geometry,
            headers={"X-Team-ID": team_id, "X-API-Key": api_key},
            timeout=timeout_seconds,
        )
    except httpx.HTTPError as exc:
        raise NotebookOracleConnectionError(
            "The oracle backend is unavailable. Start the FastAPI API and verify the base URL."
        ) from exc

    if response.status_code >= 400:
        raise NotebookOracleRequestError(_format_error_message(response))

    payload = response.json()
    return OraclePrediction(
        predicted_critical_efficiency=float(payload["predicted_critical_efficiency"]),
        model_name=str(payload["model_name"]),
        remaining_budget=_optional_int(payload.get("remaining_budget")),
        proxy_confidence_std=_optional_float(payload.get("proxy_confidence_std")),
        proxy_confidence_note=_optional_str(payload.get("proxy_confidence_note")),
    )


def query_oracle_batch(
    api_base_url: str,
    team_id: str,
    api_key: str,
    candidates: pd.DataFrame,
    include_proxy_confidence: bool = False,
    timeout_seconds: float = 10.0,
) -> pd.DataFrame:
    """Query the oracle once per candidate row and return a result table."""

    records: list[dict[str, float | int | str | None]] = []
    for row in candidates.to_dict(orient="records"):
        prediction = query_oracle(
            api_base_url=api_base_url,
            team_id=team_id,
            api_key=api_key,
            geometry={key: float(value) for key, value in row.items()},
            include_proxy_confidence=include_proxy_confidence,
            timeout_seconds=timeout_seconds,
        )
        records.append(
            {
                **row,
                "predicted_critical_efficiency": prediction.predicted_critical_efficiency,
                "model_name": prediction.model_name,
                "remaining_budget": prediction.remaining_budget,
                "proxy_confidence_std": prediction.proxy_confidence_std,
                "proxy_confidence_note": prediction.proxy_confidence_note,
            }
        )

    return pd.DataFrame.from_records(records)


def _optional_float(value: Any) -> float | None:
    """Convert an optional value to float when present."""

    if value is None:
        return None
    return float(value)


def _optional_int(value: Any) -> int | None:
    """Convert an optional value to int when present."""

    if value is None:
        return None
    return int(value)


def _optional_str(value: Any) -> str | None:
    """Convert an optional value to string when present."""

    if value is None:
        return None
    return str(value)


def _format_error_message(response: httpx.Response) -> str:
    """Convert a backend error response into a notebook-friendly message."""

    try:
        payload: dict[str, Any] = response.json()
    except ValueError:
        return f"Oracle request failed with status {response.status_code}."

    if isinstance(payload.get("validation_errors"), list):
        validation_lines = []
        for item in payload["validation_errors"]:
            location = " -> ".join(str(part) for part in item.get("loc", []))
            message = item.get("msg", "Invalid value.")
            validation_lines.append(f"{location}: {message}")
        if validation_lines:
            return "Request validation failed:\n- " + "\n- ".join(validation_lines)

    detail = payload.get("detail")
    if isinstance(detail, str) and detail:
        return detail

    error = payload.get("error")
    if isinstance(error, str) and error:
        return error

    return f"Oracle request failed with status {response.status_code}."
