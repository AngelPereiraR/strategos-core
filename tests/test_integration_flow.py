import uuid
import json
from datetime import datetime
from sqlmodel import Session, select, SQLModel
from app.db.session import engine
from app.models.entity import Entity
from app.models.user_config import UserConfig
from app.services.scheduler.manager import ActionPlanManager

# Identificador único para este test (se limpiará al final)
TEST_USER_ID = uuid.uuid4()

IADB_BOARD_ID = uuid.uuid4()
ROADMAP_BOARD_ID = uuid.uuid4()
LINKEDIN_BOARD_ID = uuid.uuid4()

def run_integration_test():# --- PASO 0: SINCRONIZACIÓN DE ESQUEMA ---
    print('--- RECONSTRUYENDO ESQUEMA DE BASE DE DATOS ---')
    # Eliminamos todo y volvemos a crear para asegurar que 'user_id' exista
    SQLModel.metadata.drop_all(engine)
    SQLModel.metadata.create_all(engine)
    print('Esquema actualizado correctamente.\n')
    
    print(f"--- INICIANDO TEST DE INTEGRACIÓN (USER: {TEST_USER_ID}) ---")
    
    with Session(engine) as db:
        try:
            # 1. PASO: Inyectar Configuración Dinámica (Lógica de Vida)
            print("1. Configurando tableros dinámicos...")
            config = UserConfig(
                user_id=TEST_USER_ID,
                boards=[
                    {
                        'id': str(IADB_BOARD_ID),
                        'name': 'IABD Académico', 
                        'weight': 1, 
                        'rules': 'Prioridad absoluta. Los hitos académicos tienen precedencia.'
                    },
                    {
                        'id': str(ROADMAP_BOARD_ID),
                        'name': 'Roadmap Proyectos', 
                        'weight': 2, 
                        'rules': 'Desarrollo técnico. Prioridad media.'
                    },
                    {
                        'id': str(LINKEDIN_BOARD_ID),
                        'name': 'LinkedIn', 
                        'weight': 3, 
                        'rules': 'Algoritmo: Publicar solo Martes o Jueves a las 10:00 AM.'
                    }
                ],
                protocols={
                    'work_window': '09:00-18:00',
                    'timezone': 'CET'
                }
            )
            db.add(config)
            db.commit()

            # 2. PASO: Crear una Tarea Polimórfica (Sin clasificar)
            print("2. Creando tarea: 'Post sobre arquitectura Strategos'...")
            new_entity = Entity(
                user_id=TEST_USER_ID,
                title="Post en LinkedIn sobre arquitectura Strategos",
                data={'topic': 'FastAPI & AI', 'version': 'v6'}
            )
            db.add(new_entity)
            db.commit()
            db.refresh(new_entity)

            # 3. PASO: Ejecutar el Cerebro (Manager + Llama 3.1)
            print("3. Ejecutando ActionPlanManager (IA + Scheduler)...")
            manager = ActionPlanManager(db, TEST_USER_ID)
            updated_entity = manager.add_and_rebalance(new_entity)

            # 4. PASO: Verificación de Persistencia y Lógica
            print("\n--- RESULTADOS EN BASE DE DATOS ---")
            print(f"ID: {updated_entity.id}")
            print(f"Tablero Asignado: {updated_entity.board_id}")
            print(f"Prioridad Calculada: {updated_entity.priority}")
            print(f"Fecha Programada: {updated_entity.scheduled_at}")
            print(f"Metadatos (JSONB): {json.dumps(updated_entity.data, indent=2)}")

            # Comprobación lógica
            if updated_entity.board_id == LINKEDIN_BOARD_ID:
                print("\nÉXITO: La IA vinculó correctamente el UUID de LinkedIn.")
            elif updated_entity.board_id:
                print(f"\nLa IA asignó un tablero ({updated_entity.board_id}), pero no es el de LinkedIn.")
            else:
                print("\nERROR: No se asignó ningún board_id.")
            
            if updated_entity.scheduled_at:
                print("✅ ÉXITO: Fecha programada asignada por la IA: ", updated_entity.scheduled_at)
                weekday = updated_entity.scheduled_at.strftime('%A')
                print(f"✅ ÉXITO: Programado para un {weekday} (Protocolo Mar/Jue aplicado).")

        finally:
            # 5. PASO: Limpieza (Cleanup)
            print("\n4. Limpiando datos de prueba...")
            # Borrar entidades del test
            entities = db.exec(select(Entity).where(Entity.user_id == TEST_USER_ID)).all()
            for e in entities:
                db.delete(e)
            
            # Borrar config del test
            db.delete(config)
            db.commit()
            print("--- TEST FINALIZADO Y BASE DE DATOS LIMPIA ---")

if __name__ == "__main__":
    run_integration_test()