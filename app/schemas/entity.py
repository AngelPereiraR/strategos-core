from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime
from uuid import UUID

class EntityCreate(BaseModel):
    title: str
    priority: int = 1
    data: Dict[str, Any] = {}
    scheduled_at: Optional[datetime] = None
    duration_minutes: int = 30

class EntityRead(EntityCreate):
    id: UUID
    created_at: datetime
    updated_at: datetime