from getpass import getpass
from werkzeug.security import generate_password_hash
from database import get_db

name = input("Staff full name: ").strip()
email = input("Staff email: ").strip()
role = input("Role (admin/officer): ").strip().lower()
if role not in ("admin", "officer"):
    raise SystemExit("Role must be admin or officer")
password = getpass("Password (minimum 8 characters): ")
if len(password) < 8:
    raise SystemExit("Password must contain at least 8 characters")
db = get_db(); cur = db.cursor()
try:
    cur.execute("INSERT INTO staff_users (name,email,password_hash,role) VALUES (%s,%s,%s,%s)", (name,email,generate_password_hash(password),role))
    db.commit(); print("Staff account created. Open /staff-login to sign in.")
except Exception as e:
    db.rollback(); print("Could not create staff account:", e)
finally:
    cur.close(); db.close()
