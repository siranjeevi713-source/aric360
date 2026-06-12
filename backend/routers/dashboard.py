"""
Dashboard Router – Stats, Compliance Score, Activity Feed
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import get_db
import models
import schemas

router = APIRouter()


@router.get("/stats", response_model=schemas.DashboardStats)
def get_dashboard_stats(db: Session = Depends(get_db)):
    total_circulars = db.query(models.Circular).count()
    total_maps = db.query(models.MAP).count()
    maps_completed = db.query(models.MAP).filter(models.MAP.status == "Completed").count()
    maps_pending = db.query(models.MAP).filter(models.MAP.status.in_(["Pending", "In Progress"])).count()
    maps_overdue = db.query(models.MAP).filter(models.MAP.status == "Overdue").count()
    
    # Calculate compliance score
    compliance_score = 0.0
    if total_maps > 0:
        compliance_score = round((maps_completed / total_maps) * 100, 1)
    
    # Total penalty exposure from all incomplete MAPs
    total_penalty = db.query(func.sum(models.MAP.penalty_exposure)).filter(
        models.MAP.status != "Completed"
    ).scalar() or 0.0
    
    active_departments = db.query(models.Department).count()
    
    return schemas.DashboardStats(
        total_circulars=total_circulars,
        total_maps=total_maps,
        maps_completed=maps_completed,
        maps_pending=maps_pending,
        maps_overdue=maps_overdue,
        compliance_score=compliance_score,
        total_penalty_exposure=total_penalty,
        active_departments=active_departments
    )


@router.get("/activity")
def get_activity_feed(limit: int = 20, db: Session = Depends(get_db)):
    """Return the most recent audit log entries as the live activity feed."""
    logs = db.query(models.AuditLog).order_by(
        models.AuditLog.timestamp.desc()
    ).limit(limit).all()
    
    return [
        {
            "id": log.id,
            "user": log.user_email,
            "action": log.action,
            "details": log.details,
            "timestamp": log.timestamp.isoformat() if log.timestamp else None
        }
        for log in logs
    ]


@router.get("/department-scores")
def get_department_scores(db: Session = Depends(get_db)):
    """Return per-department compliance score."""
    departments = db.query(models.Department).all()
    results = []
    for dept in departments:
        total = db.query(models.MAP).filter(models.MAP.department_id == dept.id).count()
        completed = db.query(models.MAP).filter(
            models.MAP.department_id == dept.id,
            models.MAP.status == "Completed"
        ).count()
        score = round((completed / total) * 100, 1) if total > 0 else 100.0
        results.append({
            "department": dept.name,
            "email": dept.email,
            "total_maps": total,
            "completed_maps": completed,
            "score": score,
        })
    return results
