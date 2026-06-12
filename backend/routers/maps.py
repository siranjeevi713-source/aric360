"""
MAPs Router – List, Filter, Update Status
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from database import get_db
import models
import schemas

router = APIRouter()


@router.get("/", response_model=list[schemas.MAPOut])
def list_maps(
    department: Optional[str] = None,
    risk: Optional[str] = None,
    status: Optional[str] = None,
    source: Optional[str] = None,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    query = db.query(models.MAP).options(joinedload(models.MAP.department))
    
    if department:
        query = query.join(models.Department).filter(models.Department.name == department)
    if risk:
        query = query.filter(models.MAP.risk_score == risk)
    if status:
        query = query.filter(models.MAP.status == status)
    if source:
        query = query.join(models.Circular).filter(models.Circular.source == source)
    if search:
        query = query.filter(
            models.MAP.title.ilike(f"%{search}%") |
            models.MAP.map_id_str.ilike(f"%{search}%")
        )
    
    return query.order_by(models.MAP.created_at.desc()).offset(skip).limit(limit).all()


@router.get("/stats")
def get_map_stats(db: Session = Depends(get_db)):
    """Quick counts for the MAPs dashboard header."""
    total = db.query(models.MAP).count()
    completed = db.query(models.MAP).filter(models.MAP.status == "Completed").count()
    pending = db.query(models.MAP).filter(models.MAP.status == "Pending").count()
    in_progress = db.query(models.MAP).filter(models.MAP.status == "In Progress").count()
    overdue = db.query(models.MAP).filter(models.MAP.status == "Overdue").count()
    return {
        "total": total,
        "completed": completed,
        "pending": pending,
        "in_progress": in_progress,
        "overdue": overdue,
    }


@router.get("/{map_id}", response_model=schemas.MAPOut)
def get_map(map_id: int, db: Session = Depends(get_db)):
    m = db.query(models.MAP).options(joinedload(models.MAP.department)).filter(models.MAP.id == map_id).first()
    if not m:
        raise HTTPException(status_code=404, detail="MAP not found")
    return m


@router.patch("/{map_id}/status")
def update_map_status(map_id: int, status: str, db: Session = Depends(get_db)):
    """Update MAP status: Pending, In Progress, Completed, Overdue."""
    m = db.query(models.MAP).filter(models.MAP.id == map_id).first()
    if not m:
        raise HTTPException(status_code=404, detail="MAP not found")
    
    m.status = status
    db.commit()
    
    db.add(models.AuditLog(
        user_email="system",
        action="MAP_STATUS_UPDATE",
        details=f"{m.map_id_str} status changed to {status}"
    ))
    db.commit()
    
    return {"map_id": m.map_id_str, "new_status": status}
