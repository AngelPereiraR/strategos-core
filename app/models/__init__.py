# app/models/__init__.py
from .user import User
from .entity import Entity
from .user_config import UserConfig

# Esto expone las clases y asegura que SQLModel.metadata las vea a todas
__all__ = ["User", "Entity", "UserConfig"]