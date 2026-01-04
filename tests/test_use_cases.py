import uuid
from datetime import datetime
from sqlmodel import Session, SQLModel
from app.core.security import get_password_hash
from app.db.session import engine
from app.models.entity import Entity
from app.models.user import User
from app.models.user_config import UserConfig
from app.services.scheduler.manager import ActionPlanManager

# Setup de identidades para el test
USER_ID = uuid.uuid4()
IABD_ID = uuid.uuid4()
LINKEDIN_ID = uuid.uuid4()
ROADMAP_ID = uuid.uuid4()

def run_advanced_test():
    print('--- INICIANDO SIMULACION DE ESCENARIOS ESTRATEGOS ---')
    SQLModel.metadata.drop_all(engine)
    SQLModel.metadata.create_all(engine)

    with Session(engine) as db:
        # 0. EL ESLABÓN PERDIDO: Crear el usuario real en la DB
        test_user = User(
            id=USER_ID,
            email="test@strategos.ai",
            hashed_password=get_password_hash("test_password"),
            is_active=True
        )
        db.add(test_user)
        db.commit() # Confirmamos el usuario para que la FK sea valida
        print(f'Usuario de prueba creado: {USER_ID}')
        
        # 1. PREPARACION: Inyectar la Logica de Vida (Configuracion)
        config = UserConfig(
            user_id=USER_ID,
            boards=[
                {
                    'id': str(IABD_ID), 
                    'name': 'IABD Academico',
                    'weight': 1,
                    'rules': 'SOLO para Examenes, Clases y Entregas Universitarias. Prioridad 1. Inamovible.'
                },
                {
                    'id': str(LINKEDIN_ID), 
                    'name': 'LinkedIn', 
                    'weight': 3,
                    'rules': 'Publicaciones de red social. Slot rigido: Martes o Jueves a las 10:00 AM. Si el slot esta ocupado, SALTA al siguiente dia permitido.'
                },
                {
                    'id': str(ROADMAP_ID), 
                    'name': 'Roadmap Proyectos',
                    'weight': 2,
                    'rules': 'Tareas de desarrollo, codigo y arquitectura. Prioridad 2. Desplazable.'
                }
            ],
            protocols={'work_window': '09:00-18:00'}
        )
        db.add(config)
        db.commit()

        manager = ActionPlanManager(db, USER_ID)

        # CASO A: El Hito Academico Fijo (Regla de Preservacion)
        print('\nCASO A: Creando Examen AWS (IABD)...')
        exam = Entity(
            user_id=USER_ID,
            title='Examen Final AWS',
            is_fixed=True, # No se puede mover
            scheduled_at=datetime(2026, 1, 6, 10, 0), # Martes 6 a las 10:00
            data={'type': 'exam'}
        )
        manager.add_and_rebalance(exam)
        db.commit()
        print(f'Confirmado: {exam.title} fijado para el {exam.scheduled_at}')

        # CASO B: Conflicto de LinkedIn (Algoritmo de Slots Libres)
        # El martes a las 10:00 ya esta el examen. La IA deberia detectar el conflicto 
        # y saltar al proximo slot disponible (Jueves 8 a las 10:00).
        print('\nCASO B: Creando Post LinkedIn (Detectando colision con Examen)...')
        post = Entity(
            user_id=USER_ID,
            title='Post sobre Cloud Computing',
            data={'platform': 'LinkedIn'}
        )
        manager.add_and_rebalance(post)
        db.commit()
        print(f'Resultado LinkedIn: Programado para {post.scheduled_at} ({post.scheduled_at.strftime("%A")})')

        # CASO C: La Ventana Deslizante (Rolling Window)
        # Una tarea del roadmap que debe entrar en los proximos 7 dias.
        print('\nCASO C: Añadiendo tarea de Roadmap...')
        task = Entity(
            user_id=USER_ID,
            title='Desarrollo de Modulo Auth',
            data={'project': 'Strategos'}
        )
        manager.add_and_rebalance(task)
        db.commit()
        print(f'Resultado Roadmap: Asignado a {task.board_id} con prioridad {task.priority}')
        
        # --- CASO D: Reprogramación con Conflicto ---
        print("\nCASO D: Moviendo 'Modulo Auth' al Jueves 08/01 a las 09:45 (Pre-LinkedIn)...")
        
        # Simulamos que el usuario edita la fecha manualmente en el Frontend
        task.scheduled_at = datetime(2026, 1, 8, 9, 45)
        
        # Re-procesamos con el Manager
        manager.add_and_rebalance(task)
        db.commit()
        db.refresh(task)
        db.refresh(post) # Refrescamos el post de LinkedIn para ver si se movio

        print(f"Resultado Roadmap: {task.scheduled_at}")
        print(f"Estado Post LinkedIn: {post.scheduled_at} (Debe seguir a las 10:00)")
        
        if task.scheduled_at != datetime(2026, 1, 8, 9, 45):
            print("ÉXITO: El sistema detectó la colisión y reubicó la tarea flexible.")
        else:
            print("AVISO: La tarea se mantuvo, verificar logs de colisión en metadatos.")

if __name__ == '__main__':
    run_advanced_test()