from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select
from typing import List
from uuid import UUID

from app.api import deps
from app.models.entity import Entity
from app.models.user import User
from app.services.scheduler.manager import ActionPlanManager

router = APIRouter()

@router.post("/", response_model=Entity)
def create_entity(
    *,
    db: Session = Depends(deps.get_db),
    entity_in: Entity,
    current_user: User = Depends(deps.get_current_user)
):
    """
    Crea una nueva entidad y ejecuta el rebalanceo inteligente de Strategos.
    """
    # Forzamos que la entidad pertenezca al usuario autenticado
    entity_in.user_id = current_user.id
    
    manager = ActionPlanManager(db, current_user.id)
    # add_and_rebalance ya se encarga de persistir y resolver colisiones
    return manager.add_and_rebalance(entity_in)

@router.get("/", response_model=List[Entity])
def read_entities(
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user)
):
    """
    Recupera todas las entidades (Canvas Vivos) del usuario autenticado.
    """
    statement = select(Entity).where(Entity.user_id == current_user.id)
    return db.exec(statement).all()

@router.get("/{entity_id}", response_model=Entity)
def read_entity(
    entity_id: UUID,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user)
) -> Entity:
    """
    Obtiene una entidad específica verificando propiedad.
    """
    entity = db.get(Entity, entity_id)
    if not entity or entity.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Entity not found")
    return entity

@router.put("/{entity_id}", response_model=Entity)
def update_entity(
    *,
    db: Session = Depends(deps.get_db),
    entity_id: UUID,
    entity_in: Entity,
    current_user: User = Depends(deps.get_current_user)
):
    """
    Actualiza una entidad y recalcula el plan de acción si hay cambios temporales.
    """
    db_entity = db.get(Entity, entity_id)
    if not db_entity or db_entity.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Entity not found")
    
    # Actualizamos los campos permitidos del modelo original
    update_data = entity_in.dict(exclude_unset=True)
    for key, value in update_data.items():
        if key != "user_id": # Protección extra: nunca cambiar el dueño
            setattr(db_entity, key, value)
    
    # Al actualizar, volvemos a pasar por el Manager para validar integridad
    manager = ActionPlanManager(db, current_user.id)
    return manager.add_and_rebalance(db_entity)

@router.delete("/{entity_id}")
def delete_entity(
    entity_id: UUID,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_user)
):
    """
    Elimina una entidad del sistema.
    """
    entity = db.get(Entity, entity_id)
    if not entity or entity.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Entity not found")
    
    db.delete(entity)
    db.commit()
    return {"status": "success", "message": "Entity deleted"}