from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
from app.db.session import get_session
from app.services.scheduler.manager import ActionPlanManager
from app.schemas.scheduler import EmergencySimulation

router = APIRouter()

@router.post('/simulate-emergency')
def simulate_emergency(
    payload: EmergencySimulation, 
    db: Session = Depends(get_session)
):
    """
    Gatilla la Reactividad Total: Desplaza el plan de acción 
    respetando prioridades y tareas fijas.
    """
    manager = ActionPlanManager(db, payload.user_id)
    
    try:
        # Ejecutamos la lógica de desplazamiento masivo
        updated_count = manager.handle_emergency(
            duration=payload.duration_minutes,
            start_at=payload.start_at
        )
        return {
            'status': 'success',
            'message': f'Plan recalculado. {updated_count} tareas desplazadas.',
            'reason': payload.reason
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))