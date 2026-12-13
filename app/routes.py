"""Flask routes and request handling for the tracker UI."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from flask import (
    Flask,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from .analysis import build_summary, render_charts
from .models import MaintenanceRecord, ValidationError, Vehicle
from .repository import VehicleRepository
from .validation import record_from_form, vehicle_from_form


def get_repository() -> VehicleRepository:
    return current_app.extensions["vehicle_repository"]


def _form_data(form: Mapping[str, str] | None) -> dict[str, str]:
    return dict(form or {})


def _find_vehicle(vehicle_id: int) -> Vehicle:
    vehicle = get_repository().get_vehicle(vehicle_id)
    if vehicle is None:
        abort(404)
    return vehicle


def _find_record(record_id: int) -> MaintenanceRecord:
    record = get_repository().get_record(record_id)
    if record is None:
        abort(404)
    return record


def register_routes(app: Flask) -> None:
    """Register all web routes on the application."""

    @app.context_processor
    def inject_year() -> dict[str, int]:
        from datetime import date

        return {"current_year": date.today().year}

    @app.get("/")
    def dashboard() -> str:
        repository = get_repository()
        vehicles = repository.list_vehicles()
        summary = build_summary(vehicles, repository.analysis_rows())
        vehicle_chart, service_chart = render_charts(summary)
        return render_template(
            "dashboard.html",
            summary=summary,
            vehicle_chart=vehicle_chart,
            service_chart=service_chart,
        )

    @app.get("/vehicles")
    def vehicles() -> str:
        return render_template("vehicles.html", vehicles=get_repository().list_vehicles())

    @app.route("/vehicles/new", methods=("GET", "POST"))
    def new_vehicle() -> str:
        if request.method == "POST":
            try:
                vehicle = vehicle_from_form(request.form)
            except ValidationError as error:
                flash(str(error), "error")
                return render_template(
                    "vehicle_form.html",
                    vehicle=None,
                    form_data=_form_data(request.form),
                    heading="Add vehicle",
                )
            created = get_repository().create_vehicle(vehicle)
            flash(f"{created.name} was added.", "success")
            return redirect(url_for("vehicle_detail", vehicle_id=created.id))
        return render_template(
            "vehicle_form.html", vehicle=None, form_data={}, heading="Add vehicle"
        )

    @app.get("/vehicles/<int:vehicle_id>")
    def vehicle_detail(vehicle_id: int) -> str:
        vehicle = _find_vehicle(vehicle_id)
        records = get_repository().list_records(vehicle_id)
        return render_template("vehicle_detail.html", vehicle=vehicle, records=records)

    @app.route("/vehicles/<int:vehicle_id>/edit", methods=("GET", "POST"))
    def edit_vehicle(vehicle_id: int) -> str:
        vehicle = _find_vehicle(vehicle_id)
        if request.method == "POST":
            try:
                updated = vehicle_from_form(request.form, vehicle_id=vehicle_id)
            except ValidationError as error:
                flash(str(error), "error")
                return render_template(
                    "vehicle_form.html",
                    vehicle=vehicle,
                    form_data=_form_data(request.form),
                    heading=f"Edit {vehicle.name}",
                )
            if get_repository().update_vehicle(updated) is None:
                abort(404)
            flash(f"{updated.name} was updated.", "success")
            return redirect(url_for("vehicle_detail", vehicle_id=vehicle_id))
        return render_template(
            "vehicle_form.html", vehicle=vehicle, form_data={}, heading=f"Edit {vehicle.name}"
        )

    @app.post("/vehicles/<int:vehicle_id>/delete")
    def delete_vehicle(vehicle_id: int):
        vehicle = _find_vehicle(vehicle_id)
        get_repository().delete_vehicle(vehicle_id)
        flash(f"{vehicle.name} and its maintenance records were deleted.", "success")
        return redirect(url_for("vehicles"))

    @app.route("/vehicles/<int:vehicle_id>/records/new", methods=("GET", "POST"))
    def new_record(vehicle_id: int) -> str:
        vehicle = _find_vehicle(vehicle_id)
        if request.method == "POST":
            try:
                record = record_from_form(request.form, vehicle_id)
            except ValidationError as error:
                flash(str(error), "error")
                return render_template(
                    "record_form.html",
                    vehicle=vehicle,
                    record=None,
                    form_data=_form_data(request.form),
                    heading="Add maintenance record",
                )
            get_repository().create_record(record)
            flash("Maintenance record added.", "success")
            return redirect(url_for("vehicle_detail", vehicle_id=vehicle_id))
        return render_template(
            "record_form.html",
            vehicle=vehicle,
            record=None,
            form_data={},
            heading="Add maintenance record",
        )

    @app.route("/records/<int:record_id>/edit", methods=("GET", "POST"))
    def edit_record(record_id: int) -> str:
        record = _find_record(record_id)
        vehicle = _find_vehicle(record.vehicle_id)
        if request.method == "POST":
            try:
                updated = record_from_form(request.form, vehicle.id or 0, record_id=record_id)
            except ValidationError as error:
                flash(str(error), "error")
                return render_template(
                    "record_form.html",
                    vehicle=vehicle,
                    record=record,
                    form_data=_form_data(request.form),
                    heading="Edit maintenance record",
                )
            if get_repository().update_record(updated) is None:
                abort(404)
            flash("Maintenance record updated.", "success")
            return redirect(url_for("vehicle_detail", vehicle_id=vehicle.id))
        return render_template(
            "record_form.html",
            vehicle=vehicle,
            record=record,
            form_data={},
            heading="Edit maintenance record",
        )

    @app.post("/records/<int:record_id>/delete")
    def delete_record(record_id: int):
        record = _find_record(record_id)
        get_repository().delete_record(record_id)
        flash("Maintenance record deleted.", "success")
        return redirect(url_for("vehicle_detail", vehicle_id=record.vehicle_id))

    @app.errorhandler(404)
    def not_found(error: Any):
        return render_template("error.html", code=404, message="That page or record was not found."), 404

    @app.errorhandler(500)
    def server_error(error: Any):
        return render_template(
            "error.html",
            code=500,
            message="Something went wrong while processing that request. Your data was not changed.",
        ), 500

