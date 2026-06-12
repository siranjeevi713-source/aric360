"""
Admin Router – Departments, Users, Settings, Seed Data, Chat
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
import models
import schemas
from routers.auth import hash_password

router = APIRouter()


# ── Departments ───────────────────────────────────────────────────────────────

@router.get("/departments", response_model=list[schemas.DepartmentOut])
def list_departments(db: Session = Depends(get_db)):
    return db.query(models.Department).all()


@router.post("/departments", response_model=schemas.DepartmentOut)
def create_department(req: schemas.DepartmentCreate, db: Session = Depends(get_db)):
    existing = db.query(models.Department).filter(models.Department.name == req.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Department already exists")
    dept = models.Department(name=req.name, email=req.email, head_name=req.head_name)
    db.add(dept)
    db.commit()
    db.refresh(dept)
    return dept


@router.patch("/departments/{dept_id}", response_model=schemas.DepartmentOut)
def update_department(dept_id: int, req: schemas.DepartmentCreate, db: Session = Depends(get_db)):
    dept = db.query(models.Department).filter(models.Department.id == dept_id).first()
    if not dept:
        raise HTTPException(status_code=404, detail="Department not found")
    dept.name = req.name
    dept.email = req.email
    dept.head_name = req.head_name
    db.commit()
    db.refresh(dept)
    return dept


# ── Users ─────────────────────────────────────────────────────────────────────

@router.get("/users", response_model=list[schemas.UserOut])
def list_users(db: Session = Depends(get_db)):
    return db.query(models.User).all()


@router.patch("/users/{user_id}", response_model=schemas.UserOut)
def update_user(user_id: int, role: Optional[str] = None, department_id: Optional[int] = None, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if role:
        user.role = role
    if department_id is not None:
        user.department_id = department_id
    db.commit()
    db.refresh(user)
    return user


# ── Settings ──────────────────────────────────────────────────────────────────

@router.get("/settings")
def get_all_settings(db: Session = Depends(get_db)):
    settings = db.query(models.Setting).all()
    return {s.key: s.value for s in settings}


@router.post("/settings")
def save_setting(req: schemas.SettingUpdate, db: Session = Depends(get_db)):
    existing = db.query(models.Setting).filter(models.Setting.key == req.key).first()
    if existing:
        existing.value = req.value
    else:
        db.add(models.Setting(key=req.key, value=req.value))
    db.commit()
    return {"key": req.key, "status": "saved"}


# ── Audit Logs ────────────────────────────────────────────────────────────────

@router.get("/audit-logs")
def list_audit_logs(limit: int = 100, db: Session = Depends(get_db)):
    logs = db.query(models.AuditLog).order_by(models.AuditLog.timestamp.desc()).limit(limit).all()
    return [
        {
            "id": l.id,
            "user": l.user_email,
            "action": l.action,
            "details": l.details,
            "timestamp": l.timestamp.isoformat() if l.timestamp else None
        }
        for l in logs
    ]


# ── Seed Data ─────────────────────────────────────────────────────────────────

@router.post("/seed")
def seed_database(db: Session = Depends(get_db)):
    """Populate the database with initial demo data for presentation."""
    # Check if already seeded
    if db.query(models.Department).count() > 0:
        return {"status": "Already seeded"}
    
    # Create departments
    departments_data = [
        {"name": "Compliance", "email": "compliance@abcbank.com", "head_name": "Arun Kumar"},
        {"name": "Risk", "email": "risk@abcbank.com", "head_name": "Rajesh Mehta"},
        {"name": "IT", "email": "it@abcbank.com", "head_name": "Priya Sharma"},
        {"name": "Operations", "email": "operations@abcbank.com", "head_name": "Sridhar R."},
        {"name": "Legal", "email": "legal@abcbank.com", "head_name": "Kavitha Suresh"},
        {"name": "HR", "email": "hr@abcbank.com", "head_name": "Deepa Nair"},
        {"name": "Finance", "email": "finance@abcbank.com", "head_name": "Vijay K."},
    ]
    depts = {}
    for d in departments_data:
        dept = models.Department(**d)
        db.add(dept)
        db.flush()
        depts[d["name"]] = dept.id
    
    # Create users
    users_data = [
        {"email": "admin@abcbank.com", "full_name": "System Admin", "role": "admin", "password": "admin123"},
        {"email": "cco@abcbank.com", "full_name": "Arun Kumar (CCO)", "role": "cco", "password": "cco123", "department_id": depts["Compliance"]},
        {"email": "reviewer@abcbank.com", "full_name": "Priya Sharma", "role": "reviewer", "password": "review123", "department_id": depts["IT"]},
        {"email": "auditor@abcbank.com", "full_name": "Kavitha Suresh", "role": "auditor", "password": "audit123"},
    ]
    for u in users_data:
        pwd = u.pop("password")
        user = models.User(**u, hashed_password=hash_password(pwd))
        db.add(user)
    
    # Create sample circulars
    from datetime import datetime, timedelta
    circulars_data = [
        {"circular_id_str": "RBI/2026/145", "title": "KYC Amendment – Re-KYC Timeline Revision", "source": "RBI", "status": "Processed", "maps_count": 5, "published_date": datetime(2026, 6, 11)},
        {"circular_id_str": "RBI/2026/144", "title": "AML Policy Revision Guidelines", "source": "RBI", "status": "Processed", "maps_count": 3, "published_date": datetime(2026, 6, 10)},
        {"circular_id_str": "SEBI/2026/089", "title": "Investor Grievance Redressal Framework", "source": "SEBI", "status": "Pending", "maps_count": 0, "published_date": datetime(2026, 6, 10)},
        {"circular_id_str": "IRDAI/2026/037", "title": "Health Insurance Product Guidelines 2026", "source": "IRDAI", "status": "Processed", "maps_count": 4, "published_date": datetime(2026, 6, 9)},
        {"circular_id_str": "RBI/2026/143", "title": "Digital Lending Guidelines Amendment", "source": "RBI", "status": "Processed", "maps_count": 6, "published_date": datetime(2026, 6, 8)},
    ]
    circ_ids = {}
    for c in circulars_data:
        circ = models.Circular(**c)
        db.add(circ)
        db.flush()
        circ_ids[c["circular_id_str"]] = circ.id
    
    # Create sample MAPs
    maps_data = [
        {"map_id_str": "MAP-001", "title": "Complete Re-KYC for High-Risk Accounts", "description": "All high-risk accounts must have KYC updated within 90 days.", "department_id": depts["Operations"], "circular_id": circ_ids["RBI/2026/145"], "deadline_days": 90, "evidence_required": "KYC Completion Report", "risk_score": "High", "penalty_exposure": 25.0, "status": "In Progress"},
        {"map_id_str": "MAP-002", "title": "Update AML Policy Document", "description": "Revise AML policy per new RBI guidelines on customer due diligence.", "department_id": depts["Compliance"], "circular_id": circ_ids["RBI/2026/145"], "deadline_days": 30, "evidence_required": "Updated AML Policy PDF", "risk_score": "Critical", "penalty_exposure": 45.0, "status": "Overdue"},
        {"map_id_str": "MAP-003", "title": "Staff AML Awareness Training", "description": "All staff must complete mandatory 4-hour AML training.", "department_id": depts["HR"], "circular_id": circ_ids["RBI/2026/144"], "deadline_days": 45, "evidence_required": "Training Attendance Sheet", "risk_score": "Medium", "penalty_exposure": 10.0, "status": "Completed"},
        {"map_id_str": "MAP-004", "title": "Implement MFA for Internet Banking", "description": "MFA must be enabled for all internet banking customers.", "department_id": depts["IT"], "circular_id": circ_ids["RBI/2026/143"], "deadline_days": 60, "evidence_required": "MFA Implementation Certificate", "risk_score": "High", "penalty_exposure": 18.0, "status": "In Progress"},
        {"map_id_str": "MAP-005", "title": "Review Loan Restructuring Applications", "description": "All COVID loan restructuring applications must be reviewed.", "department_id": depts["Risk"], "circular_id": circ_ids["RBI/2026/143"], "deadline_days": 30, "evidence_required": "Signed Audit Report PDF", "risk_score": "Critical", "penalty_exposure": 38.0, "status": "Overdue"},
        {"map_id_str": "MAP-006", "title": "SEBI Investor Grievance Update", "description": "Update investor grievance framework per SEBI circular.", "department_id": depts["Legal"], "circular_id": circ_ids["SEBI/2026/089"], "deadline_days": 60, "evidence_required": "Updated Grievance Policy Document", "risk_score": "Medium", "penalty_exposure": 12.0, "status": "Pending"},
        {"map_id_str": "MAP-007", "title": "Health Insurance Product Filing", "description": "All health products must be refiled with IRDAI.", "department_id": depts["Compliance"], "circular_id": circ_ids["IRDAI/2026/037"], "deadline_days": 90, "evidence_required": "Product Filing Submission Receipt", "risk_score": "Low", "penalty_exposure": 5.0, "status": "Pending"},
        {"map_id_str": "MAP-008", "title": "Cyber Security Audit Completion", "description": "CERT-In empanelled auditor must conduct cybersecurity audit.", "department_id": depts["IT"], "circular_id": circ_ids["RBI/2026/143"], "deadline_days": 60, "evidence_required": "Third-party Cyber Audit Report", "risk_score": "High", "penalty_exposure": 22.0, "status": "Pending"},
    ]
    for m in maps_data:
        db.add(models.MAP(**m))
    
    db.commit()
    
    return {
        "status": "Seeded successfully",
        "departments": len(departments_data),
        "users": len(users_data),
        "circulars": len(circulars_data),
        "maps": len(maps_data)
    }


# ── AI Chatbot ────────────────────────────────────────────────────────────────

@router.post("/chat", response_model=schemas.ChatResponse)
def ai_chatbot(req: schemas.ChatRequest, db: Session = Depends(get_db)):
    """Process a compliance question using Gemini AI."""
    try:
        from ai_processor import chatbot_response
        reply = chatbot_response(req.message)
    except Exception as e:
        reply = f"AI is currently unavailable. Error: {str(e)}. Please check your Gemini API key in Settings."
    
    db.add(models.AuditLog(
        user_email="user",
        action="AI_CHAT",
        details=f"Q: {req.message[:100]}"
    ))
    db.commit()
    
    return schemas.ChatResponse(reply=reply)
