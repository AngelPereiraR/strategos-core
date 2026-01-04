from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from app.api import deps
from app.models.user import User
from app.models.user_config import UserConfig
from app.schemas.user_config import UserConfigRead, UserConfigCreate

router = APIRouter()

@router.get('/', response_model=UserConfigRead)
def get_user_config(
    *,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user) # Extrae el ID del Token
):
    """Recupera la configuración y mandatos del usuario autenticado."""
    
    # Buscamos la configuración que pertenezca al ID del token
    config = db.exec(
        select(UserConfig).where(UserConfig.user_id == current_user.id)
    ).first()
    
    if not config:
        # Creamos una configuración base automática vinculada al usuario
        config = UserConfig(user_id=current_user.id, boards=[], protocols={})
        db.add(config)
        db.commit()
        db.refresh(config)
        
    return config

@router.put('/', response_model=UserConfigRead)
def update_user_config(
    *,
    config_in: UserConfigCreate, 
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user)
):
    """Sincroniza la jerarquía dinámica y pesos del usuario autenticado."""
    
    config = db.exec(
        select(UserConfig).where(UserConfig.user_id == current_user.id)
    ).first()
    
    if not config:
        # Si por alguna razón no existe, la creamos al vuelo
        config = UserConfig(user_id=current_user.id)
    
    # Sincronización de datos
    config.boards = [b.dict() for b in config_in.boards]
    config.protocols = config_in.protocols
    
    db.add(config)
    db.commit()
    db.refresh(config)
    return config