from sqlmodel import SQLModel, Field, Column, JSON, Relationship
from typing import List, Dict, Any, Optional, TYPE_CHECKING
from uuid import UUID, uuid4

if TYPE_CHECKING:
    from app.models.user import User

class UserConfig(SQLModel, table=True):
    __tablename__ = 'user_config'
    
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    
    # CORRECCIÓN: Clave foránea explícita y relación
    user_id: UUID = Field(
        index=True, 
        unique=True, 
        foreign_key='user.id'
    )
    
    # Definición de Tableros: [{'id': 'uuid', 'name': 'IABD', 'weight': 1, 'rules': '...'}]
    boards: List[Dict[str, Any]] = Field(default_factory=list, sa_column=Column(JSON))
    
    # Protocolos Horarios Globales (Ventana de trabajo, festivos, etc.)
    protocols: Dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSON))

    # CORRECCIÓN: Relación inversa hacia User
    user: Optional['User'] = Relationship(back_populates='config')