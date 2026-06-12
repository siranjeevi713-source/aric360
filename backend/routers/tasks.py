"""
Tasks Router – My Tasks, Assign, Update Progress
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
import models
import schemas

router = APIRouter()


@router.get("/", response_model=list[schemas.TaskOut])
def list_tasks(
    assigned_to: Optional[str] = None,
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    query = db.query(models.Task)
    if assigned_to:
        query = query.filter(models.Task.assigned_to_email == assigned_to)
    if status:
        query = query.filter(models.Task.status == status)
    return query.order_by(models.Task.due_date.asc()).offset(skip).limit(limit).all()


@router.post("/", response_model=schemas.TaskOut)
def create_task(req: schemas.TaskCreate, db: Session = Depends(get_db)):
    """Create a task from a MAP and assign it to a user."""
    # Check MAP exists
    m = db.query(models.MAP).filter(models.MAP.id == req.map_id).first()
    if not m:
        raise HTTPException(status_code=404, detail="MAP not found")
    
    count = db.query(models.Task).count() + 1
    task_id_str = f"TASK-{str(count).zfill(3)}"
    
    task = models.Task(
        task_id_str=task_id_str,
        map_id=req.map_id,
        assigned_to_email=req.assigned_to_email,
        due_date=req.due_date,
        status="Pending"
    )
    db.add(task)
    
    # Update MAP status
    m.status = "In Progress"
    
    db.commit()
    db.refresh(task)
    
    db.add(models.AuditLog(
        user_email="system",
        action="TASK_ASSIGN",
        details=f"Task {task_id_str} assigned to {req.assigned_to_email} for {m.map_id_str}"
    ))
    db.commit()
    
    return task


@router.patch("/{task_id}/progress")
def update_task_progress(task_id: int, progress: int, db: Session = Depends(get_db)):
    """Update task progress (0-100) and auto-complete if 100."""
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task.progress = min(progress, 100)
    if progress >= 100:
        task.status = "Completed"
    elif progress > 0:
        task.status = "In Progress"
    
    db.commit()
    return {"task_id": task.task_id_str, "progress": task.progress, "status": task.status}


@router.patch("/{task_id}/status")
def update_task_status(task_id: int, status: str, db: Session = Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task.status = status
    db.commit()
    return {"task_id": task.task_id_str, "new_status": status}
