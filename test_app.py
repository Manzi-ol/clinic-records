import os
import tempfile
import unittest
from datetime import date, timedelta

from app import create


class AppCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.app = create(os.path.join(self.tmp, "test.db"))
        self.app.config.update(TESTING=True)
        self.c = self.app.test_client()


class ClinicTests(AppCase):
    def test_patient_history(self):
        r = self.c.get("/patients/1")
        self.assertIn(b"Amoxicillin", r.data)
        self.assertIn(b"Follow-up", r.data)

    def test_book_future_appointment(self):
        future = (date.today() + timedelta(days=3)).isoformat()
        self.c.post("/book", data={"patient_id": "2", "doctor": "Dr. Uwase", "date": future, "reason": "Checkup"})
        self.assertIn(b"Checkup", self.c.get("/patients/2").data)

    def test_reject_past_appointment(self):
        self.c.post("/book", data={"patient_id": "2", "doctor": "Dr. Uwase", "date": "2020-01-01"})
        self.assertIn(b"cannot be in the past", self.c.get("/patients/2").data)

    def test_prescription_can_be_added(self):
        self.c.post(
            "/t/prescriptions/new",
            data={"patient_id": "2", "drug": "Paracetamol", "dosage": "1g", "notes": "", "date": "2026-12-01"},
        )
        self.assertIn(b"Paracetamol", self.c.get("/patients/2").data)

    def test_missing_patient_returns_404(self):
        response = self.c.get("/patients/999")
        self.assertEqual(response.status_code, 404)
        self.assertIn(b"Patient not found", response.data)

    def test_book_rejects_unknown_patient(self):
        future = (date.today() + timedelta(days=1)).isoformat()
        response = self.c.post(
            "/book",
            data={"patient_id": "999", "doctor": "Dr. Uwase", "date": future, "reason": "Checkup"},
            follow_redirects=False,
        )
        self.assertEqual(response.status_code, 302)
        self.assertIn("/t/patients/", response.headers["Location"])
        self.assertIn(b"Unknown patient", self.c.get("/t/patients/").data)

    def test_book_rejects_missing_doctor(self):
        future = (date.today() + timedelta(days=1)).isoformat()
        self.c.post("/book", data={"patient_id": "2", "doctor": "   ", "date": future, "reason": "Checkup"})
        page = self.c.get("/patients/2").data
        self.assertIn(b"cannot be in the past", page)
        self.assertNotIn(b"Checkup", page)

    def test_book_accepts_today(self):
        today = date.today().isoformat()
        self.c.post("/book", data={"patient_id": "2", "doctor": "Dr. Uwase", "date": today, "reason": "Same day"})
        self.assertIn(b"Same day", self.c.get("/patients/2").data)

    def test_today_page_shows_only_todays_appointments(self):
        today = date.today().isoformat()
        future = (date.today() + timedelta(days=5)).isoformat()
        self.c.post("/book", data={"patient_id": "2", "doctor": "Dr. Today", "date": today, "reason": "Today visit"})
        self.c.post("/book", data={"patient_id": "2", "doctor": "Dr. Later", "date": future, "reason": "Future visit"})

        page = self.c.get("/today").data
        self.assertIn(b"Dr. Today", page)
        self.assertNotIn(b"Dr. Later", page)
        self.assertIn(b"appointment(s) today", page)
