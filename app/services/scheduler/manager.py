# app/services/scheduler/manager.py
import json
from uuid import UUID
from datetime import datetime, timedelta
from sqlmodel import Session, select
from app.services.ai.groq_client import GroqService
from app.services.scheduler.engine import SchedulerEngine
from app.models.entity import Entity
from app.models.user_config import UserConfig

class ActionPlanManager:
    def __init__(self, db: Session, user_id):
        self.db = db
        self.user_id = user_id
        self.engine = SchedulerEngine(db, user_id)
        self.ai = GroqService()

    def add_and_rebalance(self, entity: Entity):
        # 1. Recuperar configuracion y mapa de tiempo futuro
        user_config = self.db.exec(select(UserConfig).where(UserConfig.user_id == self.user_id)).first()
        boards = user_config.boards if user_config else []
        
        now = datetime.utcnow()
        # Solo miramos hacia adelante para no saturar a la IA
        existing = self.db.exec(
            select(Entity).where(
                Entity.user_id == self.user_id, 
                Entity.scheduled_at >= now
            )
        ).all()
        
        # Mapa de tiempo con etiquetas de bloqueo explicitas
        slots = []
        for t in existing:
            if t.id != entity.id:
                tipo = 'BLOQUEO INAMOVIBLE' if (t.is_fixed or t.is_rigid) else 'FLEXIBLE'
                slots.append(f"- {t.scheduled_at.strftime('%Y-%m-%d %H:%M')} : {t.title} [{tipo}]")
        
        time_map = "!!! ATENCION: LOS SIGUIENTES SLOTS ESTAN TOTALMENTE PROHIBIDOS !!!\n"
        for t in existing:
            time_map += f"PROHIBIDO -> {t.scheduled_at.strftime('%Y-%m-%d %H:%M')} (Tarea: {t.title})\n"
        
        entity_context = {
            **entity.data,
            "current_schedule": entity.scheduled_at.isoformat() if entity.scheduled_at else None,
            "is_fixed": entity.is_fixed,
            "is_rigid": entity.is_rigid
        }

        # 2. Analisis de la IA
        raw_analysis = self.ai.analyze_task(entity.title, entity_context, boards, time_map)
        analysis_json = json.loads(raw_analysis)
        suggestions = analysis_json.get('suggested_update', {})

        # 3. Aplicar Sugerencias (Priorizando Rigidez)
        entity.is_rigid = suggestions.get('is_rigid', False)
        entity.is_fixed = suggestions.get('is_fixed', False)
        
        if 'board_id' in analysis_json:
            entity.board_id = UUID(str(analysis_json['board_id'])) if analysis_json['board_id'] else None
        
        if 'priority_calculated' in suggestions:
            entity.priority = suggestions['priority_calculated']
        
        if suggestions.get('scheduled_at'):
            try:
                entity.scheduled_at = datetime.strptime(suggestions['scheduled_at'], '%Y-%m-%d %H:%M')
            except ValueError:
                pass

        entity.data = {
            **entity.data, 
            **suggestions.get('metadata', {}),
            'ia_thought': analysis_json.get('thought_process'),
            'ia_insight': suggestions.get('ia_notes')
        }

        self.db.add(entity)
        self.db.commit()
        self.db.refresh(entity)

        # 4. Balanceo Fisico: Aqui es donde se protege el slot
        if not entity.is_rigid:
            self.engine.resolve_collisions(entity.id)
            self.db.refresh(entity)
        return entity

    def handle_emergency(self, duration: int, start_at: str = None):
        impact_start = datetime.strptime(start_at, '%Y-%m-%d %H:%M') if start_at else datetime.utcnow()

        affected_tasks = self.db.exec(
            select(Entity).where(Entity.user_id == self.user_id, Entity.scheduled_at >= impact_start).order_by(Entity.scheduled_at)
        ).all()

        for task in affected_tasks:
            if task.is_rigid or task.is_fixed:
                task.data['emergency_conflict'] = True
                self.db.add(task)
                continue
            
            task.scheduled_at += timedelta(minutes=duration)
            self.db.add(task)
        
        self.db.commit()
        return len(affected_tasks)