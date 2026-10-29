from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr

from app.models import Rol


class UsuarioLeer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    correo: EmailStr
    rol: Rol
    activo: bool
    creado_en: datetime
