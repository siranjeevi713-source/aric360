"""
Reports Router – Generate compliance reports
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import get_db
import models

router = APIRouter()


@router.get("/compliance-summary")
def compliance_summary(db: Session = Depends(get_db)):
    """Generate a compliance summary report data."""
    departments = db.query(models.Department).all()
    dept_data = []
    
    for dept in departments:
        total = db.query(models.MAP).filter(models.MAP.department_id == dept.id).count()
        completed = db.query(models.MAP).filter(
            models.MAP.department_id == dept.id,
            models.MAP.status == "Completed"
        ).count()
        overdue = db.query(models.MAP).filter(
            models.MAP.department_id == dept.id,
            models.MAP.status == "Overdue"
        ).count()
        penalty = db.query(func.sum(models.MAP.penalty_exposure)).filter(
            models.MAP.department_id == dept.id,
            models.MAP.status != "Completed"
        ).scalar() or 0.0
        
        dept_data.append({
            "department": dept.name,
            "total_maps": total,
            "completed": completed,
            "overdue": overdue,
            "score": round((completed / total * 100), 1) if total else 100.0,
            "penalty_exposure": penalty
        })
    
    total_maps = db.query(models.MAP).count()
    total_completed = db.query(models.MAP).filter(models.MAP.status == "Completed").count()
    total_circulars = db.query(models.Circular).count()
    total_evidence = db.query(models.Evidence).count()
    
    return {
        "overall_score": round((total_completed / total_maps * 100), 1) if total_maps else 100.0,
        "total_circulars": total_circulars,
        "total_maps": total_maps,
        "total_evidence": total_evidence,
        "department_breakdown": dept_data
    }


@router.get("/penalty-exposure")
def penalty_exposure(db: Session = Depends(get_db)):
    """Get penalty exposure breakdown by risk level."""
    risk_levels = ["Critical", "High", "Medium", "Low"]
    result = []
    
    for risk in risk_levels:
        count = db.query(models.MAP).filter(
            models.MAP.risk_score == risk,
            models.MAP.status != "Completed"
        ).count()
        
        penalty = db.query(func.sum(models.MAP.penalty_exposure)).filter(
            models.MAP.risk_score == risk,
            models.MAP.status != "Completed"
        ).scalar() or 0.0
        
        result.append({
            "risk_level": risk,
            "maps_count": count,
            "total_penalty": penalty
        })
    
    return result


@router.get("/circular-summary")
def circular_summary(db: Session = Depends(get_db)):
    """Summary of circulars by source."""
    sources = ["RBI", "SEBI", "IRDAI"]
    result = []
    
    for source in sources:
        total = db.query(models.Circular).filter(models.Circular.source == source).count()
        processed = db.query(models.Circular).filter(
            models.Circular.source == source,
            models.Circular.status == "Processed"
        ).count()
        
        maps_count = db.query(func.sum(models.Circular.maps_count)).filter(
            models.Circular.source == source
        ).scalar() or 0
        
        result.append({
            "source": source,
            "total_circulars": total,
            "processed": processed,
            "maps_generated": maps_count
        })
    
    return result
