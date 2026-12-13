"""SQLite persistence layer implementing full CRUD operations."""

from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from collections.abc import Iterator
from typing import Any

from .decorators import timed
from .models import MaintenanceRecord, Vehicle


class VehicleRepository:
    """Read and write vehicles and maintenance records in SQLite."""

    def __init__(self, database_path: str, seed_path: str | None = None) -> None:
        self.database_path = str(database_path)
        self.seed_path = seed_path

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        connection = self._connect()
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    @timed
    def initialize(self) -> None:
        """Create tables and seed an empty database once."""
        Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        with self._connection() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS vehicles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    make TEXT NOT NULL,
                    model TEXT NOT NULL,
                    year INTEGER NOT NULL,
                    mileage INTEGER NOT NULL CHECK (mileage >= 0)
                );
                CREATE TABLE IF NOT EXISTS maintenance_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    vehicle_id INTEGER NOT NULL REFERENCES vehicles(id) ON DELETE CASCADE,
                    service_type TEXT NOT NULL,
                    service_date TEXT NOT NULL,
                    mileage INTEGER NOT NULL CHECK (mileage >= 0),
                    cost REAL NOT NULL CHECK (cost >= 0),
                    notes TEXT NOT NULL DEFAULT ''
                );
                """
            )
            vehicle_count = connection.execute("SELECT COUNT(*) FROM vehicles").fetchone()[0]
            if vehicle_count == 0:
                self._seed(connection)

    def _seed(self, connection: sqlite3.Connection) -> None:
        if not self.seed_path or not Path(self.seed_path).exists():
            return
        with Path(self.seed_path).open(encoding="utf-8") as seed_file:
            seed_data = json.load(seed_file)
        for vehicle_data in seed_data.get("vehicles", []):
            cursor = connection.execute(
                """
                INSERT INTO vehicles (name, make, model, year, mileage)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    vehicle_data["name"],
                    vehicle_data["make"],
                    vehicle_data["model"],
                    vehicle_data["year"],
                    vehicle_data["mileage"],
                ),
            )
            vehicle_id = cursor.lastrowid
            for record in vehicle_data.get("records", []):
                connection.execute(
                    """
                    INSERT INTO maintenance_records
                    (vehicle_id, service_type, service_date, mileage, cost, notes)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        vehicle_id,
                        record["service_type"],
                        record["service_date"],
                        record["mileage"],
                        record["cost"],
                        record.get("notes", ""),
                    ),
                )

    @staticmethod
    def _vehicle(row: sqlite3.Row | None) -> Vehicle | None:
        if row is None:
            return None
        return Vehicle(
            id=row["id"],
            name=row["name"],
            make=row["make"],
            model=row["model"],
            year=row["year"],
            mileage=row["mileage"],
        )

    @staticmethod
    def _record(row: sqlite3.Row | None) -> MaintenanceRecord | None:
        if row is None:
            return None
        return MaintenanceRecord(
            id=row["id"],
            vehicle_id=row["vehicle_id"],
            service_type=row["service_type"],
            service_date=row["service_date"],
            mileage=row["mileage"],
            cost=row["cost"],
            notes=row["notes"],
        )

    @timed
    def list_vehicles(self) -> list[Vehicle]:
        with self._connection() as connection:
            rows = connection.execute("SELECT * FROM vehicles ORDER BY name").fetchall()
        return [self._vehicle(row) for row in rows if row is not None]

    def get_vehicle(self, vehicle_id: int) -> Vehicle | None:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT * FROM vehicles WHERE id = ?", (vehicle_id,)
            ).fetchone()
        return self._vehicle(row)

    def create_vehicle(self, vehicle: Vehicle) -> Vehicle:
        vehicle.validate()
        with self._connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO vehicles (name, make, model, year, mileage)
                VALUES (?, ?, ?, ?, ?)
                """,
                (vehicle.name, vehicle.make, vehicle.model, vehicle.year, vehicle.mileage),
            )
            vehicle.id = cursor.lastrowid
        return vehicle

    def update_vehicle(self, vehicle: Vehicle) -> Vehicle | None:
        vehicle.validate()
        if vehicle.id is None:
            return None
        with self._connection() as connection:
            cursor = connection.execute(
                """
                UPDATE vehicles
                SET name = ?, make = ?, model = ?, year = ?, mileage = ?
                WHERE id = ?
                """,
                (
                    vehicle.name,
                    vehicle.make,
                    vehicle.model,
                    vehicle.year,
                    vehicle.mileage,
                    vehicle.id,
                ),
            )
            if cursor.rowcount == 0:
                return None
        return vehicle

    def delete_vehicle(self, vehicle_id: int) -> bool:
        with self._connection() as connection:
            cursor = connection.execute("DELETE FROM vehicles WHERE id = ?", (vehicle_id,))
        return cursor.rowcount > 0

    def list_records(self, vehicle_id: int | None = None) -> list[MaintenanceRecord]:
        query = "SELECT * FROM maintenance_records"
        parameters: tuple[Any, ...] = ()
        if vehicle_id is not None:
            query += " WHERE vehicle_id = ?"
            parameters = (vehicle_id,)
        query += " ORDER BY service_date DESC, id DESC"
        with self._connection() as connection:
            rows = connection.execute(query, parameters).fetchall()
        return [self._record(row) for row in rows if row is not None]

    def get_record(self, record_id: int) -> MaintenanceRecord | None:
        with self._connection() as connection:
            row = connection.execute(
                "SELECT * FROM maintenance_records WHERE id = ?", (record_id,)
            ).fetchone()
        return self._record(row)

    def create_record(self, record: MaintenanceRecord) -> MaintenanceRecord:
        record.validate()
        with self._connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO maintenance_records
                (vehicle_id, service_type, service_date, mileage, cost, notes)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    record.vehicle_id,
                    record.service_type,
                    record.service_date,
                    record.mileage,
                    record.cost,
                    record.notes,
                ),
            )
            record.id = cursor.lastrowid
        return record

    def update_record(self, record: MaintenanceRecord) -> MaintenanceRecord | None:
        record.validate()
        if record.id is None:
            return None
        with self._connection() as connection:
            cursor = connection.execute(
                """
                UPDATE maintenance_records
                SET service_type = ?, service_date = ?, mileage = ?, cost = ?, notes = ?
                WHERE id = ?
                """,
                (
                    record.service_type,
                    record.service_date,
                    record.mileage,
                    record.cost,
                    record.notes,
                    record.id,
                ),
            )
            if cursor.rowcount == 0:
                return None
        return record

    def delete_record(self, record_id: int) -> bool:
        with self._connection() as connection:
            cursor = connection.execute(
                "DELETE FROM maintenance_records WHERE id = ?", (record_id,)
            )
        return cursor.rowcount > 0

    def analysis_rows(self) -> list[dict[str, Any]]:
        """Return joined rows used by Pandas without exposing SQL to the UI."""
        with self._connection() as connection:
            rows = connection.execute(
                """
                SELECT m.id, m.vehicle_id, v.name AS vehicle_name,
                       m.service_type, m.service_date, m.mileage, m.cost, m.notes
                FROM maintenance_records AS m
                JOIN vehicles AS v ON v.id = m.vehicle_id
                ORDER BY m.service_date
                """
            ).fetchall()
        return [dict(row) for row in rows]

