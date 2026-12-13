"""Pandas transformations and Plotly visualization helpers."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

import pandas as pd
import plotly.express as px

from .models import Vehicle


RECORD_COLUMNS = [
    "id",
    "vehicle_id",
    "vehicle_name",
    "service_type",
    "service_date",
    "mileage",
    "cost",
    "notes",
]


def maintenance_dataframe(rows: Iterable[dict[str, Any]]) -> pd.DataFrame:
    """Build a normalized DataFrame and derive a month column."""
    frame = pd.DataFrame(list(rows), columns=RECORD_COLUMNS)
    if frame.empty:
        frame["service_date"] = pd.to_datetime(pd.Series(dtype="object"))
        frame["cost"] = pd.Series(dtype="float64")
        frame["month"] = pd.Series(dtype="object")
        return frame
    frame["service_date"] = pd.to_datetime(frame["service_date"], errors="coerce")
    frame["cost"] = pd.to_numeric(frame["cost"], errors="coerce").fillna(0.0)
    frame["month"] = frame["service_date"].dt.to_period("M").astype(str)
    return frame


def build_summary(
    vehicles: Iterable[Vehicle], rows: Iterable[dict[str, Any]]
) -> dict[str, Any]:
    """Return derived totals and grouped data for the dashboard."""
    frame = maintenance_dataframe(rows)
    cost_by_vehicle = (
        frame.groupby("vehicle_name", as_index=False)
        .agg(total_cost=("cost", "sum"), service_count=("id", "count"))
        .sort_values("total_cost", ascending=False)
        if not frame.empty
        else pd.DataFrame(columns=["vehicle_name", "total_cost", "service_count"])
    )
    cost_by_service = (
        frame.groupby("service_type", as_index=False)
        .agg(total_cost=("cost", "sum"), service_count=("id", "count"))
        .sort_values("total_cost", ascending=False)
        if not frame.empty
        else pd.DataFrame(columns=["service_type", "total_cost", "service_count"])
    )
    monthly_cost = (
        frame.groupby("month", as_index=False)
        .agg(total_cost=("cost", "sum"))
        .sort_values("month")
        if not frame.empty
        else pd.DataFrame(columns=["month", "total_cost"])
    )
    return {
        "vehicle_count": len(list(vehicles)),
        "record_count": int(len(frame)),
        "total_cost": round(float(frame["cost"].sum()), 2),
        "average_cost": round(float(frame["cost"].mean()), 2) if not frame.empty else 0.0,
        "cost_by_vehicle": cost_by_vehicle.to_dict("records"),
        "cost_by_service": cost_by_service.to_dict("records"),
        "monthly_cost": monthly_cost.to_dict("records"),
    }


def _chart_frame(summary: dict[str, Any], key: str, label: str) -> pd.DataFrame:
    values = summary[key]
    if values:
        return pd.DataFrame(values)
    return pd.DataFrame({label: ["No records yet"], "total_cost": [0.0]})


def render_charts(summary: dict[str, Any]) -> tuple[str, str]:
    """Render two fully labeled charts for embedding in a Flask template."""
    vehicle_frame = _chart_frame(summary, "cost_by_vehicle", "vehicle_name")
    service_frame = _chart_frame(summary, "cost_by_service", "service_type")
    vehicle_chart = px.bar(
        vehicle_frame,
        x="vehicle_name",
        y="total_cost",
        title="Maintenance Cost by Vehicle",
        labels={"vehicle_name": "Vehicle", "total_cost": "Total cost (USD)"},
        text_auto=".2f",
    )
    service_chart = px.bar(
        service_frame,
        x="service_type",
        y="total_cost",
        title="Maintenance Cost by Service Type",
        labels={"service_type": "Service type", "total_cost": "Total cost (USD)"},
        text_auto=".2f",
        color="service_type",
    )
    return (
        vehicle_chart.to_html(
            full_html=False,
            include_plotlyjs=True,
            default_height="420px",
            default_width="100%",
        ),
        service_chart.to_html(
            full_html=False,
            include_plotlyjs=False,
            default_height="420px",
            default_width="100%",
        ),
    )

