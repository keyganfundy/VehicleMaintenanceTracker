import unittest

from app.analysis import build_summary, maintenance_dataframe, render_charts
from app.models import Vehicle


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.vehicles = [Vehicle("Daily", "Toyota", "Camry", 2018, 60000, id=1)]
        self.rows = [
            {
                "id": 1,
                "vehicle_id": 1,
                "vehicle_name": "Daily",
                "service_type": "Oil change",
                "service_date": "2026-01-10",
                "mileage": 59000,
                "cost": 50,
                "notes": "",
            },
            {
                "id": 2,
                "vehicle_id": 1,
                "vehicle_name": "Daily",
                "service_type": "Tires",
                "service_date": "2026-02-10",
                "mileage": 60000,
                "cost": 400,
                "notes": "",
            },
        ]

    def test_dataframe_derives_month_and_summary_groups_data(self):
        frame = maintenance_dataframe(self.rows)
        summary = build_summary(self.vehicles, self.rows)
        self.assertEqual(frame["month"].tolist(), ["2026-01", "2026-02"])
        self.assertEqual(summary["total_cost"], 450.0)
        self.assertEqual(summary["record_count"], 2)
        self.assertEqual(summary["cost_by_service"][0]["service_type"], "Tires")

    def test_charts_are_labeled_plotly_html(self):
        charts = render_charts(build_summary(self.vehicles, self.rows))
        self.assertEqual(len(charts), 2)
        self.assertIn("Maintenance Cost by Vehicle", charts[0])
        self.assertIn("plotly", charts[0].lower())
        self.assertIn("height:420px", charts[0])
        self.assertNotIn('<script charset="utf-8" src="https://cdn.plot.ly', charts[0])
        self.assertIn("Maintenance Cost by Service Type", charts[1])
        self.assertIn("height:420px", charts[1])

    def test_empty_analysis_is_safe(self):
        summary = build_summary([], [])
        self.assertEqual(summary["total_cost"], 0.0)
        charts = render_charts(summary)
        self.assertTrue(all(charts))


if __name__ == "__main__":
    unittest.main()

