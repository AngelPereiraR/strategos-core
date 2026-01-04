# app/api/endpoints/auth.py
from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select
from app.api import deps
from app.models.user import User
from app.models.user_config import UserConfig
from app.core import security
from app.core.config import settings
from app.schemas.auth import UserCreate, Token

router = APIRouter()

@router.post('/register', response_model=Token)
def register_user(
    *,
    db: Session = Depends(deps.get_db),
    user_in: UserCreate
):
    """
    Registra un nuevo usuario y crea su infraestructura inicial.
    """
    # 1. Verificar si ya existe
    user_exists = db.exec(select(User).where(User.email == user_in.email)).first()
    if user_exists:
        raise HTTPException(
            status_code=400,
            detail='The user with this email already exists in the system'
        )

    # 2. Crear usuario
    db_user = User(
        email=user_in.email,
        hashed_password=security.get_password_hash(user_in.password)
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    # 3. Crear configuracion inicial (Tableros por defecto)
    # Esto asegura que la IA tenga donde agendar desde el inicio
    default_config = UserConfig(
        user_id=db_user.id,
        boards=[
            {'id': 'df6750b0-8bc1-4792-8047-8c06c0411e25', 'name': 'Inbox', 'rules': 'Tareas generales sin clasificar.'},
            {'id': 'acd6a5ea-7487-47e1-94c0-1a11295798cc', 'name': 'Proyectos', 'rules': 'Tareas de desarrollo y enfoque.'}
        ]
    )
    db.add(default_config)
    db.commit()

    # 4. Devolver token de acceso inmediato
    access_token = security.create_access_token(db_user.id)
    return {'access_token': access_token, 'token_type': 'bearer'}

@router.post('/login', response_model=Token)
def login(
    db: Session = Depends(deps.get_db),
    form_data: OAuth2PasswordRequestForm = Depends()
):
    """
    OAuth2 compatible token login, para que funcione el 'Authorize' de Swagger UI.
    """
    user = db.exec(select(User).where(User.email == form_data.username)).first()
    if not user or not security.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Incorrect email or password'
        )
    elif not user.is_active:
        raise HTTPException(status_code=400, detail='Inactive user')

    access_token = security.create_access_token(user.id)
    return {'access_token': access_token, 'token_type': 'bearer'}