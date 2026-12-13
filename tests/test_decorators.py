import logging
import unittest

from app.decorators import timed


class DecoratorTests(unittest.TestCase):
    def test_timed_decorator_logs_duration_and_preserves_result(self):
        @timed
        def add(left, right):
            return left + right

        with self.assertLogs("vehicle_tracker", level=logging.INFO) as captured:
            result = add(2, 3)

        self.assertEqual(result, 5)
        self.assertIn("add completed in", captured.output[0])


if __name__ == "__main__":
    unittest.main()
