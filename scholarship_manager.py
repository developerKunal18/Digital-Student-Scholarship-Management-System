from datetime import date, datetime
from pathlib import Path
import csv

from storage import load_data, save_data


class ScholarshipManager:

    def __init__(self):
        self.students = load_data("students")
        self.scholarships = load_data("scholarships")
        self.applications = load_data("applications")

    def _save_students(self):
        save_data("students", self.students)

    def _save_scholarships(self):
        save_data("scholarships", self.scholarships)

    def _save_applications(self):
        save_data("applications", self.applications)

    @staticmethod
    def _next_id(records, prefix):
        numbers = []

        for record in records:
            record_id = record.get("id", "")

            if record_id.startswith(prefix):
                try:
                    numbers.append(int(record_id[len(prefix):]))
                except ValueError:
                    continue

        return f"{prefix}{max(numbers, default=0) + 1:04d}"

    @staticmethod
    def _validate_date(value, field_name):
        try:
            return date.fromisoformat(value)
        except (ValueError, TypeError):
            raise ValueError(f"{field_name} must use YYYY-MM-DD format.")

    @staticmethod
    def _validate_amount(value, field_name):
        try:
            amount = float(value)
        except (ValueError, TypeError):
            raise ValueError(f"{field_name} must be a valid number.")

        if amount < 0:
            raise ValueError(f"{field_name} cannot be negative.")

        return round(amount, 2)

    def _find_record(self, records, record_id, label):
        record = next(
            (item for item in records if item["id"] == record_id),
            None
        )

        if record is None:
            raise ValueError(f"{label} not found.")

        return record

    # ---------------- STUDENT MANAGEMENT ----------------

    def add_student(self, name, email, course, percentage, family_income):
        name = name.strip()
        email = email.strip().lower()
        course = course.strip()

        if not name or not email or not course:
            raise ValueError("Name, email and course are required.")

        if "@" not in email or "." not in email.split("@")[-1]:
            raise ValueError("Enter a valid email address.")

        try:
            percentage = float(percentage)
        except (ValueError, TypeError):
            raise ValueError("Percentage must be a number.")

        if not 0 <= percentage <= 100:
            raise ValueError("Percentage must be between 0 and 100.")

        family_income = self._validate_amount(
            family_income, "Family income"
        )

        if any(s["email"] == email for s in self.students):
            raise ValueError("A student with this email already exists.")

        student = {
            "id": self._next_id(self.students, "STU"),
            "name": name,
            "email": email,
            "course": course,
            "percentage": percentage,
            "family_income": family_income,
            "created_at": datetime.now().isoformat(timespec="seconds")
        }

        self.students.append(student)
        self._save_students()

        return student

    def get_students(self):
        return self.students

    def get_student(self, student_id):
        return self._find_record(
            self.students, student_id, "Student"
        )

    # ---------------- SCHOLARSHIP MANAGEMENT ----------------

    def add_scholarship(
        self,
        name,
        description,
        minimum_percentage,
        maximum_income,
        award_amount,
        start_date,
        end_date
    ):
        name = name.strip()
        description = description.strip()

        if not name or not description:
            raise ValueError("Scholarship name and description are required.")

        try:
            minimum_percentage = float(minimum_percentage)
        except (ValueError, TypeError):
            raise ValueError("Minimum percentage must be a number.")

        if not 0 <= minimum_percentage <= 100:
            raise ValueError("Minimum percentage must be between 0 and 100.")

        maximum_income = self._validate_amount(
            maximum_income, "Maximum income"
        )
        award_amount = self._validate_amount(
            award_amount, "Award amount"
        )

        if award_amount <= 0:
            raise ValueError("Award amount must be greater than zero.")

        start = self._validate_date(start_date, "Start date")
        end = self._validate_date(end_date, "End date")

        if end < start:
            raise ValueError("End date cannot be before start date.")

        if any(
            s["name"].lower() == name.lower()
            for s in self.scholarships
        ):
            raise ValueError("A scholarship with this name already exists.")

        scholarship = {
            "id": self._next_id(self.scholarships, "SCH"),
            "name": name,
            "description": description,
            "minimum_percentage": minimum_percentage,
            "maximum_income": maximum_income,
            "award_amount": award_amount,
            "start_date": start.isoformat(),
            "end_date": end.isoformat(),
            "active": True,
            "created_at": datetime.now().isoformat(timespec="seconds")
        }

        self.scholarships.append(scholarship)
        self._save_scholarships()

        return scholarship

    def get_scholarships(self, active_only=False):
        if active_only:
            return [
                scholarship for scholarship in self.scholarships
                if scholarship["active"]
            ]

        return self.scholarships

    def get_scholarship(self, scholarship_id):
        return self._find_record(
            self.scholarships, scholarship_id, "Scholarship"
        )

    def deactivate_scholarship(self, scholarship_id):
        scholarship = self.get_scholarship(scholarship_id)
        scholarship["active"] = False
        self._save_scholarships()

        return scholarship

    # ---------------- ELIGIBILITY ----------------

    def check_eligibility(self, student_id, scholarship_id):
        student = self.get_student(student_id)
        scholarship = self.get_scholarship(scholarship_id)

        reasons = []

        if not scholarship["active"]:
            reasons.append("Scholarship is inactive.")

        today = date.today()
        start = self._validate_date(
            scholarship["start_date"], "Scholarship start date"
        )
        end = self._validate_date(
            scholarship["end_date"], "Scholarship end date"
        )

        if today < start:
            reasons.append("Scholarship application period has not started.")

        if today > end:
            reasons.append("Scholarship application deadline has passed.")

        if student["percentage"] < scholarship["minimum_percentage"]:
            reasons.append(
                f"Minimum required percentage is "
                f"{scholarship['minimum_percentage']}%."
            )

        if student["family_income"] > scholarship["maximum_income"]:
            reasons.append(
                f"Maximum eligible family income is "
                f"₹{scholarship['maximum_income']:.2f}."
            )

        return {
            "eligible": len(reasons) == 0,
            "reasons": reasons
        }

    # ---------------- APPLICATION MANAGEMENT ----------------

    def apply_for_scholarship(
        self, student_id, scholarship_id, documents
    ):
        self.get_student(student_id)
        self.get_scholarship(scholarship_id)

        if isinstance(documents, str):
            documents = [
                item.strip()
                for item in documents.split(",")
                if item.strip()
            ]

        if not documents:
            raise ValueError("At least one document must be provided.")

        documents = list(dict.fromkeys(documents))

        existing = any(
            application["student_id"] == student_id
            and application["scholarship_id"] == scholarship_id
            for application in self.applications
        )

        if existing:
            raise ValueError(
                "This student has already applied for this scholarship."
            )

        eligibility = self.check_eligibility(
            student_id, scholarship_id
        )

        if not eligibility["eligible"]:
            raise ValueError(
                "Student is not eligible: " + " ".join(eligibility["reasons"])
            )

        application = {
            "id": self._next_id(self.applications, "APP"),
            "student_id": student_id,
            "scholarship_id": scholarship_id,
            "documents": documents,
            "document_verified": False,
            "status": "Submitted",
            "remarks": "",
            "payments": [],
            "applied_at": datetime.now().isoformat(timespec="seconds"),
            "reviewed_at": None
        }

        self.applications.append(application)
        self._save_applications()

        return application

    def get_applications(self, status=None):
        if status:
            return [
                application for application in self.applications
                if application["status"].lower() == status.lower()
            ]

        return self.applications

    def get_application(self, application_id):
        return self._find_record(
            self.applications, application_id, "Application"
        )

    def verify_documents(self, application_id, verified):
        application = self.get_application(application_id)

        if application["status"] not in ("Submitted", "Under Review"):
            raise ValueError(
                "Documents can only be verified before a final decision."
            )

        application["document_verified"] = bool(verified)

        self._save_applications()
        return application

    def review_application(self, application_id, decision, remarks=""):
        application = self.get_application(application_id)

        if application["status"] not in ("Submitted", "Under Review"):
            raise ValueError("This application has already been decided.")

        decision = decision.strip().title()

        if decision not in ("Approved", "Rejected"):
            raise ValueError("Decision must be Approved or Rejected.")

        if decision == "Approved" and not application["document_verified"]:
            raise ValueError(
                "Verify the documents before approving the application."
            )

        application["status"] = decision
        application["remarks"] = remarks.strip()
        application["reviewed_at"] = datetime.now().isoformat(
            timespec="seconds"
        )

        self._save_applications()
        return application

    def mark_under_review(self, application_id):
        application = self.get_application(application_id)

        if application["status"] != "Submitted":
            raise ValueError("Only submitted applications can be reviewed.")

        application["status"] = "Under Review"
        self._save_applications()

        return application

    # ---------------- SCHOLARSHIP PAYMENTS ----------------

    def record_payment(self, application_id, amount, reference):
        application = self.get_application(application_id)

        if application["status"] not in ("Approved", "Disbursed"):
            raise ValueError(
                "Payments can only be recorded for approved applications."
            )

        scholarship = self.get_scholarship(
            application["scholarship_id"]
        )

        amount = self._validate_amount(amount, "Payment amount")
        reference = reference.strip()

        if amount <= 0:
            raise ValueError("Payment amount must be greater than zero.")

        if not reference:
            raise ValueError("Payment reference is required.")

        already_paid = sum(
            payment["amount"] for payment in application["payments"]
        )

        remaining = round(
            scholarship["award_amount"] - already_paid, 2
        )

        if amount > remaining:
            raise ValueError(
                f"Payment exceeds remaining amount of ₹{remaining:.2f}."
            )

        payment = {
            "payment_id": self._next_id(
                [
                    payment
                    for app in self.applications
                    for payment in app["payments"]
                ],
                "PAY"
            ),
            "amount": amount,
            "reference": reference,
            "payment_date": date.today().isoformat()
        }

        application["payments"].append(payment)

        total_paid = round(already_paid + amount, 2)

        if total_paid >= scholarship["award_amount"]:
            application["status"] = "Disbursed"
        else:
            application["status"] = "Approved"

        self._save_applications()

        return payment

    def get_payment_summary(self, application_id):
        application = self.get_application(application_id)
        scholarship = self.get_scholarship(
            application["scholarship_id"]
        )

        paid = round(
            sum(p["amount"] for p in application["payments"]), 2
        )

        award = scholarship["award_amount"]

        return {
            "award_amount": award,
            "paid_amount": paid,
            "remaining_amount": round(award - paid, 2),
            "payments": application["payments"]
        }

    # ---------------- REPORTS ----------------

    def get_dashboard_summary(self):
        summary = {
            "total_students": len(self.students),
            "total_scholarships": len(self.scholarships),
            "active_scholarships": sum(
                1 for s in self.scholarships if s["active"]
            ),
            "total_applications": len(self.applications),
            "submitted": 0,
            "under_review": 0,
            "approved": 0,
            "rejected": 0,
            "disbursed": 0,
            "total_awarded": 0,
            "total_paid": 0
        }

        for application in self.applications:
            status = application["status"].lower()

            if status in summary:
                summary[status] += 1

            scholarship = self.get_scholarship(
                application["scholarship_id"]
            )

            if status in ("approved", "disbursed"):
                summary["total_awarded"] += scholarship["award_amount"]

            summary["total_paid"] += sum(
                payment["amount"]
                for payment in application["payments"]
            )

        summary["total_paid"] = round(summary["total_paid"], 2)
        summary["total_awarded"] = round(summary["total_awarded"], 2)

        return summary

    def export_applications(self):
        export_dir = Path(__file__).resolve().parent / "exports"
        export_dir.mkdir(exist_ok=True)

        file_path = export_dir / "scholarship_applications.csv"

        fields = [
            "application_id",
            "student_id",
            "student_name",
            "scholarship_id",
            "scholarship_name",
            "status",
            "documents_verified",
            "award_amount",
            "paid_amount",
            "remaining_amount",
            "applied_at",
            "remarks"
        ]

        with file_path.open(
            "w", newline="", encoding="utf-8-sig"
        ) as file:
            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()

            for application in self.applications:
                student = self.get_student(application["student_id"])
                scholarship = self.get_scholarship(
                    application["scholarship_id"]
                )
                payment_summary = self.get_payment_summary(
                    application["id"]
                )

                writer.writerow({
                    "application_id": application["id"],
                    "student_id": student["id"],
                    "student_name": student["name"],
                    "scholarship_id": scholarship["id"],
                    "scholarship_name": scholarship["name"],
                    "status": application["status"],
                    "documents_verified": application["document_verified"],
                    "award_amount": payment_summary["award_amount"],
                    "paid_amount": payment_summary["paid_amount"],
                    "remaining_amount": payment_summary["remaining_amount"],
                    "applied_at": application["applied_at"],
                    "remarks": application["remarks"]
                })

        return file_path
