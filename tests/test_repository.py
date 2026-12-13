import json
import tempfile
import unittest
from pathlib import Path

from app.models import MaintenanceRecord, Vehicle
from app.repository import VehicleRepository


class RepositoryCrudTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        root = Path(self.temp_dir.name)
        seed_path = root / "seed.json"
        seed_path.write_text(
            json.dumps(
                {
                    "vehicles": [
                        {
                            "name": "Seed car",
                            "make": "Mazda",
                            "model": "3",
                            "year": 2019,
                            "mileage": 40000,
                            "records": [
                                {
                                    "service_type": "Oil change",
                                    "service_date": "2026-01-01",
                                    "mileage": 39000,
                                    "cost": 50,
                                    "notes": "Seeded",
                                }
                            ],
                        }
                    ]
                }
            ),
            encoding="utf-8",
        )
        self.repository = VehicleRepository(str(root / "tracker.db"), str(seed_path))
        self.repository.initialize()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_seed_and_full_vehicle_crud(self):
        seeded = self.repository.list_vehicles()
        self.assertEqual(len(seeded), 1)
        created = self.repository.create_vehicle(Vehicle("New", "Ford", "Focus", 2017, 70000))
        self.assertIsNotNone(created.id)
        created.model = "Escape"
        self.assertIsNotNone(self.repository.update_vehicle(created))
        self.assertEqual(self.repository.get_vehicle(created.id).model, "Escape")
        self.assertTrue(self.repository.delete_vehicle(created.id))
        self.assertIsNone(self.repository.get_vehicle(created.id))

    def test_full_record_crud_and_cascade_delete(self):
        vehicle = self.repository.list_vehicles()[0]
        record = self.repository.create_record(
            MaintenanceRecord(vehicle.id, "Tires", "2026-02-01", 41000, 420.5, "Four tires")
        )
        self.assertIsNotNone(record.id)
        record.cost = 400
        self.assertIsNotNone(self.repository.update_record(record))
        self.assertEqual(self.repository.get_record(record.id).cost, 400)
        self.assertTrue(self.repository.delete_record(record.id))
        self.assertIsNone(self.repository.get_record(record.id))
        remaining = self.repository.create_record(
            MaintenanceRecord(vehicle.id, "Alignment", "2026-03-01", 41500, 89)
        )
        self.assertTrue(self.repository.delete_vehicle(vehicle.id))
        self.assertIsNone(self.repository.get_record(remaining.id))


if __name__ == "__main__":
    unittest.main()

