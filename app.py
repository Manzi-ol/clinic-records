"""Clinic Records - Patients, appointments and prescriptions"""
from flask import Response, flash, redirect, request, session, url_for
import kit
from kit import create_app as _create_app, execute, get_row, insert, money, one, page, query, rows, update_row
from datetime import date


def is_future_or_today(value):
    try:
        return date.fromisoformat(str(value)[:10]) >= date.today()
    except (TypeError, ValueError):
        return False

SPEC = {'title': 'Clinic Records', 'subtitle': 'Patients, appointments and prescriptions', 'tables': {'patients': {'label': 'Patients', 'display': 'name', 'columns': {'name': {'label': 'Name', 'type': 'text', 'required': True}, 'dob': {'label': 'Date of birth', 'type': 'date'}, 'phone': {'label': 'Phone', 'type': 'text'}, 'blood_type': {'label': 'Blood type', 'type': 'select', 'options': ['O-', 'O+', 'A-', 'A+', 'B-', 'B+', 'AB-', 'AB+']}}}, 'appointments': {'label': 'Appointments', 'columns': {'patient_id': {'label': 'Patient', 'type': 'relation', 'relation': 'patients', 'display': 'name'}, 'doctor': {'label': 'Doctor', 'type': 'text', 'required': True}, 'date': {'label': 'Date', 'type': 'date', 'required': True}, 'reason': {'label': 'Reason', 'type': 'text'}, 'status': {'label': 'Status', 'type': 'select', 'options': ['scheduled', 'seen', 'cancelled']}}}, 'prescriptions': {'label': 'Prescriptions', 'columns': {'patient_id': {'label': 'Patient', 'type': 'relation', 'relation': 'patients', 'display': 'name'}, 'drug': {'label': 'Drug', 'type': 'text', 'required': True}, 'dosage': {'label': 'Dosage', 'type': 'text'}, 'notes': {'label': 'Notes', 'type': 'textarea'}, 'date': {'label': 'Date', 'type': 'date'}}}}, 'stats': [{'label': 'Patients', 'sql': 'SELECT COUNT(*) FROM patients'}, {'label': 'Appointments', 'sql': 'SELECT COUNT(*) FROM appointments'}, {'label': 'Prescriptions', 'sql': 'SELECT COUNT(*) FROM prescriptions'}], 'seed': {'patients': [{'name': 'Aline Uwase', 'dob': '1998-04-12', 'phone': '0788000061', 'blood_type': 'O+'}, {'name': 'Eric Niyonzima', 'dob': '1985-09-30', 'phone': '0788000062', 'blood_type': 'A+'}], 'appointments': [{'patient_id': 1, 'doctor': 'Dr. Mugisha', 'date': '2026-12-10', 'reason': 'Follow-up', 'status': 'scheduled'}], 'prescriptions': [{'patient_id': 1, 'drug': 'Amoxicillin', 'dosage': '500mg twice daily', 'notes': '5 days', 'date': '2026-11-20'}]}}

def create(db_path=None):
    app = _create_app(SPEC, db_path=db_path)
    @app.route("/patients/<int:pid>")
    def patient(pid):
        p = get_row("patients", pid)
        if not p:
            return page("Not found", "<p>Patient not found.</p>"), 404
        appts = query("SELECT * FROM appointments WHERE patient_id=? ORDER BY date DESC", (pid,))
        scripts = query("SELECT * FROM prescriptions WHERE patient_id=? ORDER BY date DESC", (pid,))
        body = "<div class='card'><p>Born %s - %s</p><p>%s</p></div>" % (
            kit.esc(p["dob"] or ""), kit.esc(p["blood_type"] or ""), kit.esc(p["phone"] or ""))
        body += "<h2 style='margin-top:20px'>Appointments</h2><table><thead><tr><th>Date</th><th>Doctor</th><th>Reason</th><th>Status</th></tr></thead><tbody>"
        for a in appts:
            body += "<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
                kit.esc(a["date"]), kit.esc(a["doctor"]), kit.esc(a["reason"]), kit.esc(a["status"]))
        body += "</tbody></table><h2 style='margin-top:20px'>Prescriptions</h2>"
        body += "<table><thead><tr><th>Date</th><th>Drug</th><th>Dosage</th></tr></thead><tbody>"
        for s in scripts:
            body += "<tr><td>%s</td><td>%s</td><td>%s</td></tr>" % (kit.esc(s["date"]), kit.esc(s["drug"]), kit.esc(s["dosage"]))
        body += "</tbody></table>"
        body += "<div class='card' style='margin-top:20px'><h2>Book appointment</h2><form method='post' action='/book'>" \
                "<input type='hidden' name='patient_id' value='%d'><label>Doctor</label><input name='doctor' required>" \
                "<label>Date</label><input type='date' name='date' required><label>Reason</label><input name='reason'>" \
                "<button class='btn' type='submit' style='margin-top:10px'>Book</button></form></div>" % pid
        return page(p["name"], body, "Patient history")


    @app.route("/book", methods=["POST"])
    def book():
        try:
            pid = int(request.form.get("patient_id", "0"))
        except ValueError:
            pid = 0
        doctor = request.form.get("doctor", "").strip()
        day = request.form.get("date", "")
        if not get_row("patients", pid):
            flash("Unknown patient.", "error")
            return redirect("/t/patients/")
        if not doctor or not is_future_or_today(day):
            flash("Doctor is required and the date cannot be in the past.", "error")
        else:
            insert("appointments", {"patient_id": pid, "doctor": doctor, "date": day,
                                    "reason": request.form.get("reason", ""), "status": "scheduled"})
            flash("Appointment booked.", "success")
        return redirect("/patients/%d" % pid)


    @app.route("/today")
    def today():
        items = query("SELECT appointments.*, patients.name FROM appointments JOIN patients ON patients.id=appointments.patient_id WHERE date=date('now')")
        body = "<table><thead><tr><th>Patient</th><th>Doctor</th><th>Reason</th></tr></thead><tbody>"
        for a in items:
            body += "<tr><td>%s</td><td>%s</td><td>%s</td></tr>" % (kit.esc(a["name"]), kit.esc(a["doctor"]), kit.esc(a["reason"]))
        body += "</tbody></table>"
        return page("Today", body, "%d appointment(s) today." % len(items))
    return app

app = create()

if __name__ == "__main__":
    app.run(debug=True)
