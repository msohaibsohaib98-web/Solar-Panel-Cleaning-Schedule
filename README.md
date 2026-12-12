# Solar Panel Cleaning Scheduler and Service Log

A modular desktop application built with Python, Tkinter, and SQLite.

## Features
- Dashboard counts and recent service activity
- Customer add, edit, delete, and search
- Solar installation registration and customer linking
- Cleaning appointment scheduling and status updates
- Service log with technician and maintenance notes
- CSV export and printable HTML reports
- Local SQLite database created automatically

## Requirements
- Python 3.10 or newer recommended
- Visual Studio Code
- Tkinter (included with most standard Python installations)

No third-party packages are required.

## Project structure
```text
solar_panel_cleaning_scheduler/
├── main.py
├── database.py
├── ui_helpers.py
├── dashboard.py
├── customers.py
├── solar_panels.py
├── scheduler.py
├── service_log.py
├── reports.py
├── requirements.txt
└── README.md
```

## Run in VS Code
1. Extract the ZIP file.
2. Open the extracted `solar_panel_cleaning_scheduler` folder in VS Code.
3. Open Terminal → New Terminal.
4. Check Python:
   ```bash
   python --version
   ```
5. Run:
   ```bash
   python main.py
   ```
   On some Windows installations use `py main.py`.

The first run automatically creates `solar_cleaning.db` in the project folder.

## Suggested first test
1. Open **Customers** and add a customer.
2. Open **Solar Panels** and register an installation for that customer.
3. Open **Cleaning Scheduler** and create an appointment.
4. Open **Service Log** and record the completed cleaning.
5. Open **Reports** and export a CSV or printable HTML report.

## Data and backup
The database is `solar_cleaning.db` in the project directory. Close the app before copying this file to make a backup. Do not delete it if you want to keep your records.

## Notes
- Dates must be entered as `YYYY-MM-DD`, for example `2026-12-20`.
- Customer deletion also deletes that customer's linked panel, appointment, and service records.
- This is a local single-computer application; it does not sync data between devices.
