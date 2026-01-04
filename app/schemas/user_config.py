from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from uuid import UUID

class BoardDefinition(BaseModel):
    id: UUID
    name: str
    weight: int # Prioridad relativa (Académico > Personal)
    rules: str

class UserConfigBase(BaseModel):
    boards: List[BoardDefinition]
    time_protocols: Dict[str, Any]

class UserConfigCreate(UserConfigBase):
    user_id: UUID

class UserConfigRead(UserConfigBase):
    id: UUID
    user_id: UUID
    
class UserConfigUpdate(BaseModel):
    boards: Optional[List[Dict[str, Any]]] = None
    protocols: Optional[Dict[str, Any]] = None