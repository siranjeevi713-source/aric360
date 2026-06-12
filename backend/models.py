from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Text, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    full_name = Column(String)
    role = Column(String, default="reviewer")  # admin, cco, reviewer, auditor
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_login = Column(DateTime, nullable=True)
    
    department = relationship("Department", back_populates="users")

class Department(Base):
    __tablename__ = "departments"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    email = Column(String)
    head_name = Column(String, nullable=True)
    
    users = relationship("User", back_populates="department")
    maps = relationship("MAP", back_populates="department")

class Circular(Base):
    __tablename__ = "circulars"
    
    id = Column(Integer, primary_key=True, index=True)
    circular_id_str = Column(String, unique=True, index=True)  # e.g. RBI/2026/145
    title = Column(String)
    source = Column(String)  # RBI, SEBI, IRDAI
    url = Column(String, nullable=True)
    pdf_path = Column(String, nullable=True)
    text_content = Column(Text, nullable=True)
    published_date = Column(DateTime, nullable=True)
    status = Column(String, default="Pending")  # Pending, Processing, Processed, Failed
    maps_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    maps = relationship("MAP", back_populates="circular")

class MAP(Base):
    __tablename__ = "maps"
    
    id = Column(Integer, primary_key=True, index=True)
    map_id_str = Column(String, unique=True, index=True)  # e.g. MAP-001
    circular_id = Column(Integer, ForeignKey("circulars.id"))
    title = Column(String)
    description = Column(Text)
    department_id = Column(Integer, ForeignKey("departments.id"))
    deadline_days = Column(Integer)
    deadline_date = Column(DateTime, nullable=True)
    evidence_required = Column(String)
    status = Column(String, default="Pending")  # Pending, In Progress, Completed, Overdue
    risk_score = Column(String, default="Medium")  # Low, Medium, High, Critical
    penalty_exposure = Column(Float, default=0.0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    circular = relationship("Circular", back_populates="maps")
    department = relationship("Department", back_populates="maps")
    tasks = relationship("Task", back_populates="map")

class Task(Base):
    __tablename__ = "tasks"
    
    id = Column(Integer, primary_key=True, index=True)
    task_id_str = Column(String, unique=True, index=True)
    map_id = Column(Integer, ForeignKey("maps.id"))
    assigned_to_email = Column(String)
    due_date = Column(DateTime)
    status = Column(String, default="Pending")  # Pending, In Progress, Completed
    progress = Column(Integer, default=0)  # 0-100
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    map = relationship("MAP", back_populates="tasks")
    evidence = relationship("Evidence", back_populates="task")

class Evidence(Base):
    __tablename__ = "evidence"
    
    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"))
    file_name = Column(String)
    file_path = Column(String)
    file_size = Column(Integer, default=0)
    uploaded_by = Column(String, nullable=True)
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())
    validation_status = Column(String, default="Pending")  # Pending, PASS, PARTIAL, FAIL
    ai_reasoning = Column(Text, nullable=True)
    
    task = relationship("Task", back_populates="evidence")

class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_email = Column(String)
    action = Column(String)  # LOGIN, UPLOAD, VALIDATE, etc.
    details = Column(Text, nullable=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

class Setting(Base):
    __tablename__ = "settings"
    
    id = Column(Integer, primary_key=True, index=True)
    key = Column(String, unique=True, index=True)
    value = Column(Text)
    updated_at = Column(DateTime(timezone=True), server_default=func.now())
