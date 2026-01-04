# tests/test_db.py
from sqlmodel import create_engine, Session, text
from app.core.config import settings
import sys

# Forzar salida de consola a UTF-8 en Windows
if sys.platform == "win32":
    import codecs
    sys.stdout = codecs.getwriter("utf-8")(sys.stdout.detach())

# Engine con idioma forzado a Inglés
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"options": "-c lc_messages=es_US.UTF-8"}
)

def test_connection():
    print("--- INICIANDO TEST DE CONEXION ---")
    try:
        with Session(engine) as session:
            result = session.exec(text("SELECT 1")).first()
            if result == (1,):
                print("--- CONEXION EXITOSA ---")
    except Exception as e:
        print("--- ERROR DE CONEXION DETECTADO ---")
        # Usamos repr() para ver el error sin que los caracteres especiales rompan la consola
        print(f"Detalle técnico (raw): {repr(e)}")

if __name__ == "__main__":
    test_connection()