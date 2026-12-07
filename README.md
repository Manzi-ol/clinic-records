# Clinic Records

> Project #78 - [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol)

A clinic records app: patient profiles, appointment booking with date validation, and prescription history.

## Features

- Patient registry with date of birth and blood type
- Appointment booking with future-date validation
- Prescription history per patient
- Today's appointment list
- Patient profile with full history

## Run

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate      # macOS / Linux
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000. Data is stored in `app.db` (SQLite) next to the code.

## Routes

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/` | Dashboard |
| GET | `/t/patients/` | List Patients |
| GET/POST | `/t/patients/new` | Create Patient |
| GET/POST | `/t/patients/<id>/edit` | Edit Patient |
| POST | `/t/patients/<id>/delete` | Delete Patient |
| GET | `/t/appointments/` | List Appointments |
| GET/POST | `/t/appointments/new` | Create Appointment |
| GET/POST | `/t/appointments/<id>/edit` | Edit Appointment |
| POST | `/t/appointments/<id>/delete` | Delete Appointment |
| GET | `/t/prescriptions/` | List Prescriptions |
| GET/POST | `/t/prescriptions/new` | Create Prescription |
| GET/POST | `/t/prescriptions/<id>/edit` | Edit Prescription |
| POST | `/t/prescriptions/<id>/delete` | Delete Prescription |
| GET | `/patients/<id>` | Patient history |
| POST | `/book` | Book appointment |
| GET | `/today` | Today's list |

## Test

```bash
python -m unittest -v
```

## Layout

| File | Purpose |
|------|---------|
| `app.py` | App spec, custom routes and business rules |
| `kit.py` | Shared dashboard, CRUD screens, validation and UI |
| `test_app.py` | Tests |
| `requirements.txt` | Flask |

## How it works

Appointments are booked through a custom route that rejects past dates. The patient page joins appointments and prescriptions so a clinician sees the full history in one place.

---

Built by [Manzi](https://github.com/Manzi-ol) - Phase 4: Full Stack & Impact.

## Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Manzi-ol/clinic-records)

The repo ships a `render.yaml` blueprint, a `Procfile`, and a `Dockerfile`, so it can run on any container host:

```bash
docker build -t clinic-records .
docker run -p 8000:8000 -e PORT=8000 clinic-records
```

Static hosting: https://manzi-ol.github.io/
