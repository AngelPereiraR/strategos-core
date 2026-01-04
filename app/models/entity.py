# app/models/entity.py
from sqlmodel import SQLModel, Field, Column, JSON, Relationship # Importamos Relationship
from typing import Optional, Dict, Any, TYPE_CHECKING
from uuid import UUID, uuid4
from datetime import datetime

# Evitamos importaciones circulares para el linter
if TYPE_CHECKING:
    from app.models.user import User

class Entity(SQLModel, table=True):
    __tablename__ = 'entity'
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    
    # CORRECCIÓN: Añadimos la foreign_key explícita
    user_id: UUID = Field(index=True, foreign_key="user.id") 
    
    board_id: Optional[UUID] = Field(default=None, index=True)
    title: str
    priority: int = Field(default=1)
    
    is_fixed: bool = Field(default=False)
    is_rigid: bool = Field(default=False)
    
    data: Dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSON))
    scheduled_at: Optional[datetime] = Field(default=None, index=True)
    duration_minutes: int = Field(default=30)
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        sa_column_kwargs={'onupdate': datetime.utcnow}
    )

    # CORRECCIÓN: Relación para acceder al objeto User
    user: Optional["User"] = Relationship(back_populates="entities")