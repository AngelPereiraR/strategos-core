# app/services/scheduler/engine.py
from datetime import datetime, timedelta
from sqlmodel import Session, select
from app.models.entity import Entity

class SchedulerEngine:
    def __init__(self, db: Session, user_id):
        self.db = db
        self.user_id = user_id

    def resolve_collisions(self, trigger_id):
        now = datetime.utcnow()
        # Seleccionamos las tareas asegurando que procesamos la jerarquia correcta
        all_tasks = self.db.exec(
            select(Entity)
            .where(Entity.user_id == self.user_id, Entity.scheduled_at >= now)
            .order_by(Entity.scheduled_at.asc(), Entity.is_fixed.desc(), Entity.is_rigid.desc())
        ).all()

        for i in range(len(all_tasks) - 1):
            current = all_tasks[i]
            candidate = all_tasks[i+1]
            
            end_current = current.scheduled_at + timedelta(minutes=current.duration_minutes)
            
            if end_current > candidate.scheduled_at:
                # SI LA CANDIDATA ES RIGIDA, EL ENGINE NO TIENE JURISDICCION
                if candidate.is_rigid or candidate.is_fixed:
                    print(f"[Engine] Bloqueando desplazamiento de tarea rigida: {candidate.title}")
                    continue
                
                # SOLO desplazamos hacia adelante (nunca hacia atras)
                if candidate.scheduled_at < end_current:
                    candidate.scheduled_at = end_current
                    self.db.add(candidate)
        
        self.db.commit()