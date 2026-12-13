"""Domain models and validation errors for the tracker."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
import math


class ValidationError(ValueError):
    """Raised when user-provided data does not meet project rules."""


def _required_text(value: str, label: str) -> str:
    cleaned = str(value or "").strip()
    if not cleaned:
        raise ValidationError(f"{label} is required.")
    return cleaned


@dataclass(slots=True)
class Vehicle:
    """A vehicle tracked by the application."""

    name: str
    make: str
    model: str
    year: int
    mileage: int
    id: int | None = None

    def validate(self) -> "Vehicle":
        self.name = _required_text(self.name, "Vehicle name")
        self.make = _required_text(self.make, "Make")
        self.model = _required_text(self.model, "Model")
        if not isinstance(self.year, int) or not 1886 <= self.year <= 2100:
            raise ValidationError("Year must be a whole number from 1886 through 2100.")
        if not isinstance(self.mileage, int) or self.mileage < 0:
            raise ValidationError("Mileage must be a non-negative whole number.")
        return self


@dataclass(slots=True)
class MaintenanceRecord:
    """One maintenance event for a vehicle."""

    vehicle_id: int
    service_type: str
    service_date: str
    mileage: int
    cost: float
    notes: str = ""
    id: int | None = None

    def validate(self) -> "MaintenanceRecord":
        if not isinstance(self.vehicle_id, int) or self.vehicle_id <= 0:
            raise ValidationError("A valid vehicle is required.")
        self.service_type = _required_text(self.service_type, "Service type")
        try:
            date.fromisoformat(self.service_date)
        except (TypeError, ValueError) as exc:
            raise ValidationError("Service date must use YYYY-MM-DD format.") from exc
        if not isinstance(self.mileage, int) or self.mileage < 0:
            raise ValidationError("Mileage must be a non-negative whole number.")
        if (
            not isinstance(self.cost, (int, float))
            or not math.isfinite(float(self.cost))
            or self.cost < 0
        ):
            raise ValidationError("Cost must be a non-negative number.")
        self.cost = round(float(self.cost), 2)
        self.notes = str(self.notes or "").strip()
        return self

