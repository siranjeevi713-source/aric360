"""
Evidence Router – Upload evidence, AI validation
"""
import os
import shutil
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session

from database import get_db
import models
import schemas
from ai_processor import validate_evidence

router = APIRouter()

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "..", "uploads", "evidence")
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.get("/", response_model=list[schemas.EvidenceOut])
def list_evidence(
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    query = db.query(models.Evidence)
    if status:
        query = query.filter(models.Evidence.validation_status == status)
    return query.order_by(models.Evidence.uploaded_at.desc()).offset(skip).limit(limit).all()


@router.post("/upload")
async def upload_evidence(
    task_id: int = Form(...),
    uploaded_by: str = Form(""),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload an evidence file for a task."""
    # Check task exists
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Save file
    file_path = os.path.join(UPLOAD_DIR, f"task_{task_id}_{file.filename}")
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    
    file_size = os.path.getsize(file_path)
    
    evidence = models.Evidence(
        task_id=task_id,
        file_name=file.filename,
        file_path=file_path,
        file_size=file_size,
        uploaded_by=uploaded_by,
        validation_status="Pending"
    )
    db.add(evidence)
    db.commit()
    db.refresh(evidence)
    
    # Log
    db.add(models.AuditLog(
        user_email=uploaded_by or "system",
        action="EVIDENCE_UPLOAD",
        details=f"Evidence '{file.filename}' uploaded for task {task.task_id_str}"
    ))
    db.commit()
    
    return {
        "evidence_id": evidence.id,
        "file_name": file.filename,
        "status": "Pending",
        "message": "Evidence uploaded. Call /validate to run AI validation."
    }


@router.post("/{evidence_id}/validate")
def validate_evidence_endpoint(evidence_id: int, db: Session = Depends(get_db)):
    """Run Gemini AI validation on uploaded evidence."""
    evidence = db.query(models.Evidence).filter(models.Evidence.id == evidence_id).first()
    if not evidence:
        raise HTTPException(status_code=404, detail="Evidence not found")
    
    # Get the task and its MAP to know what evidence is expected
    task = db.query(models.Task).filter(models.Task.id == evidence.task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    map_record = db.query(models.MAP).filter(models.MAP.id == task.map_id).first()
    expected_evidence = map_record.evidence_required if map_record else "Unknown"
    
    # Call Gemini AI to validate
    try:
        result = validate_evidence(evidence.file_name, expected_evidence)
        evidence.validation_status = result.get("status", "Pending")
        evidence.ai_reasoning = result.get("reasoning", "")
        
        # If pass, mark task as completed
        if evidence.validation_status == "PASS":
            task.status = "Completed"
            task.progress = 100
            if map_record:
                # Check if all tasks for this MAP are completed
                all_tasks = db.query(models.Task).filter(models.Task.map_id == map_record.id).all()
                if all(t.status == "Completed" for t in all_tasks):
                    map_record.status = "Completed"
        
        db.commit()
    except Exception as e:
        evidence.validation_status = "Pending"
        evidence.ai_reasoning = f"AI validation error: {str(e)}"
        db.commit()
        raise HTTPException(status_code=500, detail=f"AI validation failed: {str(e)}")
    
    # Log
    db.add(models.AuditLog(
        user_email="AI",
        action="EVIDENCE_VALIDATE",
        details=f"Evidence '{evidence.file_name}' validated: {evidence.validation_status}"
    ))
    db.commit()
    
    return {
        "evidence_id": evidence.id,
        "status": evidence.validation_status,
        "ai_reasoning": evidence.ai_reasoning
    }
