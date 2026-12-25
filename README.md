# Digital Student Scholarship Management System

## Project Overview

The Digital Student Scholarship Management System is a Python-based
application designed to simplify scholarship administration in colleges
and educational institutions.

It manages student information, scholarship programs, eligibility
verification, application reviews, document verification, and payment
records.

The application uses JSON files for data storage.

## Technologies Used

- Python
- JSON
- CSV
- File Handling
- Object-Oriented Programming
- Date and Time Handling

## Features

1. Student Registration
2. Scholarship Program Management
3. Student Eligibility Checking
4. Scholarship Application Submission
5. Document Verification
6. Application Approval and Rejection
7. Scholarship Payment Management
8. Partial Payment Support
9. Payment History
10. Dashboard Reports
11. CSV Export

## Project Structure

Scholarship_Management/
- data/
  - students.json
  - scholarships.json
  - applications.json
- exports/
  - .gitkeep
- storage.py
- scholarship_manager.py
- main.py
- requirements.txt
- .gitignore
- README.md

## Installation

### Step 1: Install Python

Install Python 3.10 or above.

### Step 2: Clone the repository

git clone YOUR_REPOSITORY_URL

### Step 3: Open the project folder

cd Scholarship_Management

### Step 4: Create a virtual environment (optional)

python -m venv venv

Activate it:

Windows:
venv\Scripts\activate

Linux/Mac:
source venv/bin/activate

### Step 5: Run the application

python main.py

No external packages are required.

## Application Workflow

1. Register a student.
2. Create a scholarship program.
3. Enter scholarship eligibility requirements.
4. Check student eligibility.
5. Submit a scholarship application.
6. Verify submitted documents.
7. Review and approve or reject the application.
8. Record scholarship payments.
9. View payment history.
10. Generate dashboard reports.
11. Export applications to CSV.

## Example

Student:
- Name: Rahul Sharma
- Course: Computer Engineering
- Percentage: 85
- Annual Family Income: 150000

Scholarship:
- Name: Merit Scholarship
- Minimum Percentage: 75
- Maximum Family Income: 300000
- Award Amount: 20000

Rahul meets the eligibility requirements, provided the scholarship
application period is open.

After document verification and approval, the administrator can
record payments against the approved award.

## Application Statuses

- Submitted
- Under Review
- Approved
- Rejected
- Disbursed

Disbursed means the entire approved award amount has been recorded
as paid. Partial payments remain under Approved.

## Data Storage

All records are stored locally in JSON files.

Generated application reports are saved in the exports folder
as CSV files.

The JSON files are excluded from Git to avoid uploading personal
student information.

## Future Improvements

- Django web application interface
- MySQL database integration
- Student and administrator login
- Scholarship application document uploads
- Email notifications
- Scholarship renewal management
- PDF scholarship approval letters
- Advanced analytics and graphical reports
- Role-based access control

## Learning Outcomes

This project demonstrates:

- Python classes and objects
- JSON database operations
- CRUD operations
- Data validation
- Conditional logic
- File handling
- CSV report generation
- Date handling
- Application workflow management

