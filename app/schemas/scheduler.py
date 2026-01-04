from pydantic import BaseModel
from typing import Optional
from uuid import UUID

class EmergencySimulation(BaseModel):
    user_id: UUID
    duration_minutes: int
    reason: Optional[str] = 'Imprevisto detectado'
    start_at: Optional[str] = None