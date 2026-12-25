from storage import initialize_storage
from scholarship_manager import ScholarshipManager


def line():
    print("-" * 65)


def pause():
    input("\nPress Enter to continue...")


def show_students(manager):
    students = manager.get_students()

    if not students:
        print("No students registered.")
        return

    line()
    print("STUDENT RECORDS")
    line()

    for student in students:
        print(f"ID: {student['id']}")
        print(f"Name: {student['name']}")
        print(f"Email: {student['email']}")
        print(f"Course: {student['course']}")
        print(f"Percentage: {student['percentage']}%")
        print(f"Family Income: ₹{student['family_income']:.2f}")
        line()


def show_scholarships(manager):
    scholarships = manager.get_scholarships()

    if not scholarships:
        print("No scholarship programs available.")
        return

    line()
    print("SCHOLARSHIP PROGRAMS")
    line()

    for scholarship in scholarships:
        print(f"ID: {scholarship['id']}")
        print(f"Name: {scholarship['name']}")
        print(f"Description: {scholarship['description']}")
        print(
            f"Minimum Percentage: "
            f"{scholarship['minimum_percentage']}%"
        )
        print(
            f"Maximum Family Income: "
            f"₹{scholarship['maximum_income']:.2f}"
        )
        print(f"Award Amount: ₹{scholarship['award_amount']:.2f}")
        print(
            f"Period: {scholarship['start_date']} "
            f"to {scholarship['end_date']}"
        )
        print(f"Active: {scholarship['active']}")
        line()


def show_applications(manager):
    applications = manager.get_applications()

    if not applications:
        print("No applications found.")
        return

    line()
    print("SCHOLARSHIP APPLICATIONS")
    line()

    for application in applications:
        student = manager.get_student(application["student_id"])
        scholarship = manager.get_scholarship(
            application["scholarship_id"]
        )

        print(f"Application ID: {application['id']}")
        print(f"Student: {student['name']} ({student['id']})")
        print(f"Scholarship: {scholarship['name']}")
        print(f"Status: {application['status']}")
        print(f"Documents Verified: {application['document_verified']}")
        print(f"Remarks: {application['remarks'] or 'None'}")
        line()


def add_student_menu(manager):
    print("\nADD NEW STUDENT")

    student = manager.add_student(
        input("Student name: "),
        input("Email: "),
        input("Course: "),
        input("Academic percentage: "),
        input("Annual family income: ")
    )

    print(f"\nStudent registered successfully. ID: {student['id']}")


def add_scholarship_menu(manager):
    print("\nCREATE SCHOLARSHIP")

    scholarship = manager.add_scholarship(
        input("Scholarship name: "),
        input("Description: "),
        input("Minimum percentage: "),
        input("Maximum annual family income: "),
        input("Award amount: "),
        input("Application start date (YYYY-MM-DD): "),
        input("Application end date (YYYY-MM-DD): ")
    )

    print(
        f"\nScholarship created successfully. ID: {scholarship['id']}"
    )


def apply_menu(manager):
    print("\nSUBMIT SCHOLARSHIP APPLICATION")

    show_students(manager)
    student_id = input("Enter student ID: ").strip()

    show_scholarships(manager)
    scholarship_id = input("Enter scholarship ID: ").strip()

    result = manager.check_eligibility(
        student_id, scholarship_id
    )

    if not result["eligible"]:
        print("\nStudent is not eligible:")
        for reason in result["reasons"]:
            print(f"- {reason}")
        return

    print("\nStudent is eligible.")

    documents = input(
        "Enter submitted documents separated by commas: "
    )

    application = manager.apply_for_scholarship(
        student_id, scholarship_id, documents
    )

    print(
        f"\nApplication submitted successfully. "
        f"Application ID: {application['id']}"
    )


def eligibility_menu(manager):
    print("\nCHECK STUDENT ELIGIBILITY")

    student_id = input("Student ID: ").strip()
    scholarship_id = input("Scholarship ID: ").strip()

    result = manager.check_eligibility(
        student_id, scholarship_id
    )

    if result["eligible"]:
        print("\nStudent is eligible for this scholarship.")
    else:
        print("\nStudent is not eligible:")
        for reason in result["reasons"]:
            print(f"- {reason}")


def verify_documents_menu(manager):
    print("\nVERIFY APPLICATION DOCUMENTS")

    application_id = input("Application ID: ").strip()
    answer = input("Are all documents verified? (yes/no): ").strip().lower()

    if answer not in ("yes", "no"):
        raise ValueError("Enter yes or no.")

    application = manager.verify_documents(
        application_id, answer == "yes"
    )

    print(
        f"Document verification updated for {application['id']}."
    )


def review_menu(manager):
    print("\nREVIEW SCHOLARSHIP APPLICATION")

    show_applications(manager)

    application_id = input("Application ID: ").strip()

    print("1. Mark Under Review")
    print("2. Approve")
    print("3. Reject")

    choice = input("Select decision: ").strip()

    if choice == "1":
        application = manager.mark_under_review(application_id)
        print(f"{application['id']} marked Under Review.")

    elif choice in ("2", "3"):
        decision = "Approved" if choice == "2" else "Rejected"
        remarks = input("Enter review remarks: ")

        application = manager.review_application(
            application_id, decision, remarks
        )

        print(
            f"Application {application['id']} "
            f"has been {application['status']}."
        )

    else:
        raise ValueError("Invalid decision.")


def payment_menu(manager):
    print("\nRECORD SCHOLARSHIP PAYMENT")

    application_id = input("Application ID: ").strip()

    summary = manager.get_payment_summary(application_id)

    print(f"Award Amount: ₹{summary['award_amount']:.2f}")
    print(f"Already Paid: ₹{summary['paid_amount']:.2f}")
    print(f"Remaining: ₹{summary['remaining_amount']:.2f}")

    amount = input("Payment amount: ")
    reference = input("Payment reference number: ")

    payment = manager.record_payment(
        application_id, amount, reference
    )

    print(
        f"\nPayment recorded successfully. "
        f"Payment ID: {payment['payment_id']}"
    )


def payment_history_menu(manager):
    print("\nPAYMENT HISTORY")

    application_id = input("Application ID: ").strip()
    summary = manager.get_payment_summary(application_id)

    print(f"Award Amount: ₹{summary['award_amount']:.2f}")
    print(f"Total Paid: ₹{summary['paid_amount']:.2f}")
    print(f"Remaining: ₹{summary['remaining_amount']:.2f}")

    if not summary["payments"]:
        print("No payments recorded.")
        return

    line()

    for payment in summary["payments"]:
        print(f"Payment ID: {payment['payment_id']}")
        print(f"Amount: ₹{payment['amount']:.2f}")
        print(f"Reference: {payment['reference']}")
        print(f"Date: {payment['payment_date']}")
        line()


def dashboard_menu(manager):
    summary = manager.get_dashboard_summary()

    print("\nSCHOLARSHIP DASHBOARD")
    line()

    print(f"Total Students: {summary['total_students']}")
    print(f"Total Scholarships: {summary['total_scholarships']}")
    print(f"Active Scholarships: {summary['active_scholarships']}")
    print(f"Total Applications: {summary['total_applications']}")
    print(f"Submitted: {summary['submitted']}")
    print(f"Under Review: {summary['under_review']}")
    print(f"Approved: {summary['approved']}")
    print(f"Rejected: {summary['rejected']}")
    print(f"Fully Disbursed: {summary['disbursed']}")
    print(f"Total Awarded: ₹{summary['total_awarded']:.2f}")
    print(f"Total Paid: ₹{summary['total_paid']:.2f}")

    line()


def export_menu(manager):
    file_path = manager.export_applications()
    print(f"\nApplications exported successfully:\n{file_path}")


def deactivate_menu(manager):
    scholarship_id = input("Enter scholarship ID: ").strip()

    scholarship = manager.deactivate_scholarship(scholarship_id)

    print(
        f"Scholarship '{scholarship['name']}' "
        f"has been deactivated."
    )


def main():
    initialize_storage()
    manager = ScholarshipManager()

    menu_options = {
        "1": ("Register Student", lambda: add_student_menu(manager)),
        "2": ("View Students", lambda: show_students(manager)),
        "3": ("Create Scholarship", lambda: add_scholarship_menu(manager)),
        "4": ("View Scholarships", lambda: show_scholarships(manager)),
        "5": ("Check Eligibility", lambda: eligibility_menu(manager)),
        "6": ("Apply for Scholarship", lambda: apply_menu(manager)),
        "7": ("View Applications", lambda: show_applications(manager)),
        "8": ("Verify Documents", lambda: verify_documents_menu(manager)),
        "9": ("Review Application", lambda: review_menu(manager)),
        "10": ("Record Payment", lambda: payment_menu(manager)),
        "11": ("View Payment History", lambda: payment_history_menu(manager)),
        "12": ("Dashboard Report", lambda: dashboard_menu(manager)),
        "13": ("Export Applications to CSV", lambda: export_menu(manager)),
        "14": ("Deactivate Scholarship", lambda: deactivate_menu(manager)),
    }

    while True:
        print("\n")
        line()
        print(" DIGITAL STUDENT SCHOLARSHIP MANAGEMENT SYSTEM")
        line()

        for number, (label, _) in menu_options.items():
            print(f"{number}. {label}")

        print("0. Exit")
        line()

        choice = input("Enter your choice: ").strip()

        if choice == "0":
            print("Thank you for using the Scholarship Management System.")
            break

        selected = menu_options.get(choice)

        if selected is None:
            print("Invalid choice. Please try again.")
            pause()
            continue

        try:
            selected[1]()
        except ValueError as error:
            print(f"\nError: {error}")
        except OSError as error:
            print(f"\nFile operation error: {error}")

        pause()


if __name__ == "__main__":
    main()
