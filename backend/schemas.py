from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

# ── Auth ──────────────────────────────────────────────────────────────────────
class LoginRequest(BaseModel):
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserOut"

# ── Department ────────────────────────────────────────────────────────────────
class DepartmentBase(BaseModel):
    name: str
    email: str
    head_name: Optional[str] = None

class DepartmentCreate(DepartmentBase):
    pass

class DepartmentOut(DepartmentBase):
    id: int
    class Config:
        from_attributes = True

# ── User ──────────────────────────────────────────────────────────────────────
class UserBase(BaseModel):
    email: str
    full_name: str
    role: str
    department_id: Optional[int] = None

class UserCreate(UserBase):
    password: str

class UserOut(UserBase):
    id: int
    is_active: bool = True
    department: Optional[DepartmentOut] = None
    class Config:
        from_attributes = True

# ── Circular ──────────────────────────────────────────────────────────────────
class CircularCreate(BaseModel):
    title: str
    source: str
    circular_id_str: Optional[str] = None
    url: Optional[str] = None
    published_date: Optional[datetime] = None

class CircularOut(BaseModel):
    id: int
    circular_id_str: Optional[str] = None
    title: str
    source: str
    url: Optional[str] = None
    status: str
    maps_count: int = 0
    published_date: Optional[datetime] = None
    created_at: Optional[datetime] = None
    class Config:
        from_attributes = True

# ── MAP ───────────────────────────────────────────────────────────────────────
class MAPCreate(BaseModel):
    title: str
    description: str
    department_id: int
    circular_id: int
    deadline_days: int
    evidence_required: str
    risk_score: str = "Medium"
    penalty_exposure: float = 0.0

class MAPOut(BaseModel):
    id: int
    map_id_str: str
    title: str
    description: str
    department_id: int
    circular_id: int
    deadline_days: int
    deadline_date: Optional[datetime] = None
    evidence_required: str
    status: str
    risk_score: str
    penalty_exposure: float
    department: Optional[DepartmentOut] = None
    created_at: Optional[datetime] = None
    class Config:
        from_attributes = True

# ── Task ──────────────────────────────────────────────────────────────────────
class TaskCreate(BaseModel):
    map_id: int
    assigned_to_email: str
    due_date: datetime

class TaskOut(BaseModel):
    id: int
    task_id_str: str
    map_id: int
    assigned_to_email: str
    due_date: datetime
    status: str
    progress: int = 0
    class Config:
        from_attributes = True

# ── Evidence ──────────────────────────────────────────────────────────────────
class EvidenceOut(BaseModel):
    id: int
    task_id: int
    file_name: str
    file_path: str
    file_size: int = 0
    uploaded_by: Optional[str] = None
    uploaded_at: Optional[datetime] = None
    validation_status: str
    ai_reasoning: Optional[str] = None
    class Config:
        from_attributes = True

# ── Dashboard ─────────────────────────────────────────────────────────────────
class DashboardStats(BaseModel):
    total_circulars: int
    total_maps: int
    maps_completed: int
    maps_pending: int
    maps_overdue: int
    compliance_score: float
    total_penalty_exposure: float
    active_departments: int

# ── Settings ──────────────────────────────────────────────────────────────────
class SettingUpdate(BaseModel):
    key: str
    value: str

# ── Chat ──────────────────────────────────────────────────────────────────────
class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    reply: str

# Update forward ref
TokenResponse.model_rebuild()
