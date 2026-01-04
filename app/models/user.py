# app/models/user.py
from sqlmodel import SQLModel, Field, Relationship
from typing import List, Optional
from uuid import UUID, uuid4
from datetime import datetime

from app.models.entity import Entity
from app.models.user_config import UserConfig

class User(SQLModel, table=True):
    __tablename__ = 'user'
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    email: str = Field(unique=True, index=True, nullable=False)
    hashed_password: str = Field(nullable=False)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relaciones para asegurar la integridad
    entities: List["Entity"] = Relationship(back_populates="user")
    config: Optional["UserConfig"] = Relationship(back_populates="user")