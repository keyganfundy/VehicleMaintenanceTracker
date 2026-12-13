import unittest

from app.models import MaintenanceRecord, ValidationError, Vehicle
from app.validation import record_from_form, vehicle_from_form


class ModelValidationTests(unittest.TestCase):
    def test_vehicle_form_is_converted_to_typed_model(self):
        vehicle = vehicle_from_form(
            {"name": "Commuter", "make": "Honda", "model": "Civic", "year": "2020", "mileage": "12000"}
        )
        self.assertEqual(vehicle.year, 2020)
        self.assertEqual(vehicle.mileage, 12000)

    def test_vehicle_rejects_negative_mileage(self):
        with self.assertRaises(ValidationError):
            Vehicle("Bad", "Make", "Model", 2020, -1).validate()

    def test_record_rejects_invalid_date_and_cost(self):
        with self.assertRaises(ValidationError):
            record_from_form(
                {
                    "service_type": "Repair",
                    "service_date": "not-a-date",
                    "mileage": "100",
                    "cost": "20",
                },
                vehicle_id=1,
            )
        with self.assertRaises(ValidationError):
            MaintenanceRecord(1, "Repair", "2026-01-01", 100, -5).validate()
        with self.assertRaises(ValidationError):
            MaintenanceRecord(1, "Repair", "2026-01-01", 100, float("nan")).validate()


if __name__ == "__main__":
    unittest.main()

