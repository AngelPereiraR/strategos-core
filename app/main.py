from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import SQLModel
from app.core.config import settings
from app.db.session import engine
from app.api.v1.endpoints import auth, config, entities, scheduler

# Inicialización de la DB
def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

app = FastAPI(title=settings.PROJECT_NAME)

# Configuración de CORS para el futuro React
app.add_middleware(
    CORSMiddleware,
    allow_origins=['http://localhost:5173'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

@app.on_event('startup')
def on_startup():
    create_db_and_tables()

# Registro de rutas
app.include_router(auth.router, prefix='/api/v1/auth', tags=['Authentication'])
app.include_router(entities.router, prefix='/api/v1/entities', tags=['Entities'])
app.include_router(config.router, prefix='/api/v1/config', tags=['Config'])
app.include_router(scheduler.router, prefix='/api/v1/scheduler', tags=['Scheduler'])

@app.get('/')
def root():
    return {'status': 'Strategos Online'}