import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from app import create_app
from app.models import Vehicle


class FlaskApplicationTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        database = str(Path(self.temp_dir.name) / "app.db")
        self.app = create_app(
            {
                "TESTING": True,
                "DATABASE_PATH": database,
                "SEED_PATH": str(Path(__file__).parents[1] / "data" / "seed_data.json"),
            }
        )
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_dashboard_uses_seeded_dynamic_data(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Daily Driver", response.data)
        self.assertIn(b"Maintenance Cost by Vehicle", response.data)

    def test_invalid_vehicle_input_is_handled_without_crashing(self):
        response = self.client.post(
            "/vehicles/new",
            data={"name": "", "make": "Honda", "model": "Civic", "year": "bad", "mileage": "-1"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Year must be a whole number", response.data)

    def test_vehicle_and_record_can_be_created_through_web_flow(self):
        response = self.client.post(
            "/vehicles/new",
            data={"name": "Test car", "make": "Honda", "model": "Civic", "year": "2022", "mileage": "1000"},
        )
        self.assertEqual(response.status_code, 302)
        vehicle_id = response.location.rsplit("/", 1)[-1]
        response = self.client.post(
            f"/vehicles/{vehicle_id}/records/new",
            data={
                "service_type": "Inspection",
                "service_date": "2026-10-05",
                "mileage": "1000",
                "cost": "75.50",
                "notes": "Passed",
            },
        )
        self.assertEqual(response.status_code, 302)
        detail = self.client.get(f"/vehicles/{vehicle_id}")
        self.assertIn(b"Inspection", detail.data)

    def test_mocked_repository_isolated_from_vehicle_list_route(self):
        repository = MagicMock()
        repository.list_vehicles.return_value = [
            Vehicle("Mocked", "Test", "Car", 2024, 1, id=99)
        ]
        with patch("app.routes.get_repository", return_value=repository):
            response = self.client.get("/vehicles")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Mocked", response.data)
        repository.list_vehicles.assert_called_once_with()

    def test_missing_route_returns_friendly_404(self):
        response = self.client.get("/vehicles/999999")
        self.assertEqual(response.status_code, 404)
        self.assertIn(b"not found", response.data.lower())


if __name__ == "__main__":
    unittest.main()

