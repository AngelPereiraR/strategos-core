# app/db/session.py
import logging
from sqlmodel import create_engine, Session
from app.core.config import settings
from sqlalchemy import event
import psycopg2.extras

# Registramos el adaptador UUID para psycopg2
psycopg2.extras.register_uuid()

# Configurar el logger de SQLAlchemy para que no trunque
logging.basicConfig()
logger = logging.getLogger('sqlalchemy.engine')
logger.setLevel(logging.INFO)

# Configuramos los argumentos de conexión para ser robustos en Windows
# Forzamos UTF-8 y mensajes en inglés para evitar errores de decodificación
connect_args = {
    'options': '-c lc_messages=en_US.UTF-8',
    'client_encoding': 'utf8'
}

# El engine es el objeto global que gestiona la conexión física
engine = create_engine(
    settings.DATABASE_URL,
    echo=False,
    connect_args=connect_args,
    pool_pre_ping=True
)

# EVENT LISTENER: Captura el SQL y los parámetros SIN TRUNCAR
@event.listens_for(engine, 'before_cursor_execute')
def before_cursor_execute(conn, cursor, statement, parameters, context, execmany):
    print('\n--- [SQL EXECUTING] ---')
    print(statement)
    print('--- [PARAMETERS] ---')
    # Imprimimos el diccionario de parametros completo
    print(parameters)
    print('----------------------\n')

def get_session():
    with Session(engine) as session:
        yield session