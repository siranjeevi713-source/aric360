import os
from dotenv import load_dotenv
from database import SessionLocal
import models

load_dotenv()

db = SessionLocal()
departments = db.query(models.Department).all()
for dept in departments:
    env_key = f"DEPT_EMAIL_{dept.name.upper()}"
    email = os.getenv(env_key)
    if email:
        dept.email = email
        print(f"Updated {dept.name} email to {email}")
    else:
        # Check fallback
        if dept.name.upper() == "COMPLIANCE":
            email = os.getenv("DEPT_EMAIL_COMPLIANCE")
        elif dept.name.upper() == "RISK":
            email = os.getenv("DEPT_EMAIL_RISK")
        elif dept.name.upper() == "IT":
            email = os.getenv("DEPT_EMAIL_IT")
        elif dept.name.upper() == "OPERATIONS":
            email = os.getenv("DEPT_EMAIL_OPERATIONS")
        elif dept.name.upper() == "HR":
            email = os.getenv("DEPT_EMAIL_HR")
            
        if email:
            dept.email = email
            print(f"Updated {dept.name} email to {email} (fallback)")

db.commit()
db.close()
print("All department emails updated in database!")
