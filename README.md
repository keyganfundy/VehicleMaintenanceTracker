# Vehicle Maintenance Tracker

Vehicle Maintenance Tracker is a Flask web application for keeping a persistent history of vehicle maintenance. It stores vehicles and service records in SQLite, calculates spending summaries with Pandas, and embeds labeled Plotly charts in a dynamic dashboard.

## Run the project

From this directory, create an optional virtual environment, install dependencies, and start the application:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py
```

Open `http://127.0.0.1:5000` in a browser. The first run creates `instance/vehicles.db` and loads the included records from `data/seed_data.json`. The project has no external service, account, deployment, or login requirement.

## Test the project

Run the standard-library test suite from the project directory:

```powershell
python -m unittest discover -s tests -v
```

The tests cover model validation, repository CRUD and cascading deletes, Pandas transformations, Plotly rendering, empty-data behavior, Flask workflows, malformed form input, friendly 404 handling, and a `unittest.mock` isolation test for the repository dependency.

## Features

The dashboard shows vehicle count, record count, total cost, average service cost, monthly derived totals, an interactive Plotly maintenance-cost-by-vehicle chart, and a second fully labeled cost-by-service-type chart. The Vehicles page and detail pages support creating, reading, updating, and deleting vehicles and maintenance records. Invalid dates, missing fields, non-numeric values, negative mileage, negative costs, and missing records produce a friendly response instead of an application crash.

The code is split into domain models (`app/models.py`), form conversion and validation (`app/validation.py`), SQLite persistence (`app/repository.py`), analysis and visualizations (`app/analysis.py`), the practical timing/logging decorator (`app/decorators.py`), and Flask routes/templates (`app/routes.py` and `app/templates/`).

## Final project requirement mapping

The required read/write functionality is SQLite persistence in `app/repository.py`; records remain in `instance/vehicles.db` after the process exits. User interaction is the Flask web interface in `app/routes.py` and the dynamic Jinja templates.

The six menu picks are database integration with full CRUD, Pandas transformation with grouping and derived columns, visualization with two labeled charts including Plotly, a Flask-served dynamic HTML page, a custom `@timed` decorator that logs repository and analysis execution time, and a `unittest.mock` test that isolates the repository dependency from the vehicle-list route.

## Project structure

```text
VehicleMaintenanceTracker/
├── app/
│   ├── analysis.py
│   ├── decorators.py
│   ├── models.py
│   ├── repository.py
│   ├── routes.py
│   ├── validation.py
│   ├── static/style.css
│   └── templates/
├── data/seed_data.json
├── tests/
├── requirements.txt
└── run.py
```

