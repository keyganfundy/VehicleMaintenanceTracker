"""Single-command entry point for the Vehicle Maintenance Tracker."""

from app import create_app

app = create_app()


if __name__ == "__main__":
    app.run(debug=False)

