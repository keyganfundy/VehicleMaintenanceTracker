"""Conversion and validation helpers for Flask form data."""

from __future__ import annotations

from collections.abc import Mapping

from .models import MaintenanceRecord, ValidationError, Vehicle


def _integer(form: Mapping[str, str], field: str, label: str) -> int:
    value = str(form.get(field, "")).strip()
    if not value:
        raise ValidationError(f"{label} is required.")
    try:
        return int(value)
    except ValueError as exc:
        raise ValidationError(f"{label} must be a whole number.") from exc


def _number(form: Mapping[str, str], field: str, label: str) -> float:
    value = str(form.get(field, "")).strip()
    if not value:
        raise ValidationError(f"{label} is required.")
    try:
        return float(value)
    except ValueError as exc:
        raise ValidationError(f"{label} must be a number.") from exc


def vehicle_from_form(form: Mapping[str, str], vehicle_id: int | None = None) -> Vehicle:
    """Build and validate a vehicle from a request form."""
    return Vehicle(
        id=vehicle_id,
        name=form.get("name", ""),
        make=form.get("make", ""),
        model=form.get("model", ""),
        year=_integer(form, "year", "Year"),
        mileage=_integer(form, "mileage", "Mileage"),
    ).validate()


def record_from_form(
    form: Mapping[str, str],
    vehicle_id: int,
    record_id: int | None = None,
) -> MaintenanceRecord:
    """Build and validate a maintenance record from a request form."""
    return MaintenanceRecord(
        id=record_id,
        vehicle_id=vehicle_id,
        service_type=form.get("service_type", ""),
        service_date=form.get("service_date", ""),
        mileage=_integer(form, "mileage", "Mileage"),
        cost=_number(form, "cost", "Cost"),
        notes=form.get("notes", ""),
    ).validate()

