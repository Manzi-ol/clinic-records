import os
import tempfile
import unittest

from app import create


class AppCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.app = create(os.path.join(self.tmp, "test.db"))
        self.app.config.update(TESTING=True)
        self.c = self.app.test_client()

from datetime import date, timedelta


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
        self.c.post("/t/prescriptions/new", data={"patient_id": "2", "drug": "Paracetamol", "dosage": "1g", "notes": "", "date": "2026-12-01"})
        self.assertIn(b"Paracetamol", self.c.get("/patients/2").data)
