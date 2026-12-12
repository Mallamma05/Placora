PLACORA - ADDITIONAL MODULES PATCH

This patch preserves your existing Flask project and adds the modules from your requirements image.

ADDED: staff roles (admin/officer), student resume PDF upload, projects, certificates, company/drive entry, CGPA + branch eligibility, round/status tracking, notifications, placement reports.
EXISTING: student registration/login, dashboard, preparation, mock test, aptitude/technical practice, interview prep, company listing, applications, profile and results are retained.

IMPORTANT BACKUP
1. Make a copy of your original project folder before replacing files.
2. Copy the contents of this ZIP over your project folder and allow new files to be added.
3. Existing files app.py and templates/base.html are updated; all other existing pages are retained.

DATABASE
1. Start MySQL and ensure database.py credentials match your MySQL setup.
2. Run your existing database/placement.sql only if the database has not yet been created. Do NOT rerun it blindly because it contains sample INSERT statements.
3. Start Flask using: python app.py
4. On startup, the new module tables are created and missing columns are added conditionally. Existing records are not deleted.

CREATE STAFF LOGIN (run once for each staff account)
1. Open terminal in the project folder.
2. Run: python create_staff.py
3. Enter staff name, email, role (admin or officer), and password.
4. Open http://127.0.0.1:5000/staff-login

STUDENT FEATURES
- Student logs in normally.
- Profile page stores CGPA and skills.
- Resume & Portfolio navigation allows PDF resume upload, project details and certificate details.
- Company Apply checks minimum CGPA and allowed branches when those values are set by staff. If criteria are blank, the drive does not block the application.
- Notifications displays new drive and status updates.

STAFF FEATURES
- Staff login is separate from student login.
- Staff dashboard updates application status/round/feedback.
- Manage Companies adds new drives and broadcasts a notification.
- Send Notification broadcasts a message to students.
- Reports & Analytics displays company-wise and branch-wise counts and can be printed/saved as PDF from the browser.

RESUME STORAGE
Uploaded resumes are stored in uploads/resumes/. Keep this folder private and do not expose it as a public static folder. Only the logged-in student who owns the resume can download it through the route.

TEST ORDER
1. Run python app.py and check that the server starts.
2. Register/login as a student; update CGPA and branch in Profile.
3. Open Resume & Portfolio and test a PDF upload, project and certificate.
4. Login as staff at /staff-login and add a test company drive with min CGPA and allowed branches.
5. As student, open Companies and test eligibility.
6. Apply, then as staff update the application status and feedback.
7. As student open Notifications and Applications.
8. As staff open Reports & Analytics.

SECURITY / PRODUCTION NOTES
- Change the existing Flask secret key and database credentials before deployment.
- Use HTTPS and restrict staff account creation to trusted administrators.
- Add CSRF protection and file-size limits before public deployment.
- This patch is a college-project starter implementation, not a production security audit.
