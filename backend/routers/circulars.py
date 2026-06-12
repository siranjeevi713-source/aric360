"""
Circulars Router – Upload, List, Process with AI
"""
import os
import shutil
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session

from database import get_db
import models
import schemas
from ai_processor import extract_maps_from_text
from pdf_processor import extract_text_from_pdf
from email_sender import send_map_notification

router = APIRouter()

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "..", "uploads", "circulars")
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.get("/", response_model=list[schemas.CircularOut])
def list_circulars(
    source: Optional[str] = None,
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    query = db.query(models.Circular)
    if source:
        query = query.filter(models.Circular.source == source)
    if status:
        query = query.filter(models.Circular.status == status)
    return query.order_by(models.Circular.created_at.desc()).offset(skip).limit(limit).all()


@router.get("/{circular_id}", response_model=schemas.CircularOut)
def get_circular(circular_id: int, db: Session = Depends(get_db)):
    circular = db.query(models.Circular).filter(models.Circular.id == circular_id).first()
    if not circular:
        raise HTTPException(status_code=404, detail="Circular not found")
    return circular


@router.post("/upload")
async def upload_circular(
    file: UploadFile = File(...),
    title: str = Form(...),
    source: str = Form("RBI"),
    db: Session = Depends(get_db)
):
    """Upload a PDF circular and queue it for AI processing."""
    # Save file
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    
    # Generate unique circular ID
    count = db.query(models.Circular).count() + 1
    circ_id_str = f"{source}/{datetime.now().year}/{str(count).zfill(3)}"
    
    circular = models.Circular(
        circular_id_str=circ_id_str,
        title=title,
        source=source,
        pdf_path=file_path,
        status="Processing",
        published_date=datetime.utcnow()
    )
    db.add(circular)
    db.commit()
    db.refresh(circular)
    
    # Log it
    db.add(models.AuditLog(
        user_email="system",
        action="CIRCULAR_UPLOAD",
        details=f"Circular '{title}' uploaded from {source}"
    ))
    db.commit()
    
    return {"id": circular.id, "circular_id": circ_id_str, "status": "Processing"}


@router.post("/{circular_id}/process")
def process_circular(circular_id: int, db: Session = Depends(get_db)):
    """Extract text from circular PDF and generate MAPs using Gemini AI."""
    circular = db.query(models.Circular).filter(models.Circular.id == circular_id).first()
    if not circular:
        raise HTTPException(status_code=404, detail="Circular not found")
    
    # Step 1: Extract text from PDF
    try:
        text = extract_text_from_pdf(circular.pdf_path)
        circular.text_content = text
    except Exception as e:
        circular.status = "Failed"
        db.commit()
        raise HTTPException(status_code=500, detail=f"PDF extraction failed: {str(e)}")
    
    # Step 2: Call Gemini AI to extract MAPs
    try:
        ai_maps = extract_maps_from_text(text)
    except Exception as e:
        circular.status = "Failed"
        db.commit()
        raise HTTPException(status_code=500, detail=f"AI processing failed: {str(e)}")
    
    # Step 3: Create MAP records
    existing_count = db.query(models.MAP).count()
    created_maps = []
    
    for i, map_data in enumerate(ai_maps):
        map_id_str = f"MAP-{str(existing_count + i + 1).zfill(3)}"
        
        # Find or default department
        dept = db.query(models.Department).filter(
            models.Department.name == map_data.get("department", "Compliance")
        ).first()
        
        new_map = models.MAP(
            map_id_str=map_id_str,
            circular_id=circular.id,
            title=map_data.get("title", "Untitled Obligation"),
            description=map_data.get("description", ""),
            department_id=dept.id if dept else 1,
            deadline_days=map_data.get("deadline_days", 90),
            evidence_required=map_data.get("evidence_required", "Compliance document"),
            risk_score=map_data.get("risk_score", "Medium"),
            penalty_exposure=map_data.get("penalty_exposure", 0.0),
            status="Pending"
        )
        db.add(new_map)
        db.flush()
        created_maps.append(map_id_str)

        # Send real email notification
        if dept:
            send_map_notification(
                dept_email=dept.email,
                dept_name=dept.name,
                map_id=map_id_str,
                map_title=new_map.title,
                deadline_days=new_map.deadline_days,
                risk_score=new_map.risk_score,
                evidence_required=new_map.evidence_required,
                circular_title=circular.title,
                attachment_path=circular.pdf_path
            )
    
    # Update circular status
    circular.status = "Processed"
    circular.maps_count = len(created_maps)
    db.commit()
    
    # Log
    db.add(models.AuditLog(
        user_email="system",
        action="AI_PROCESS",
        details=f"AI generated {len(created_maps)} MAPs from circular '{circular.title}'"
    ))
    db.commit()
    
    return {
        "circular_id": circular.id,
        "status": "Processed",
        "maps_created": len(created_maps),
        "map_ids": created_maps
    }
