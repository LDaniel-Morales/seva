from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models import Rol


class UsuarioLeer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    correo: EmailStr
    rol: Rol
    activo: bool
    creado_en: datetime


class UsuarioListado(UsuarioLeer):
    """Fila de la gestión de usuarios: incluye cuántas valoraciones ha hecho."""

    valoraciones: int


class UsuarioCrear(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    nombre: str = Field(min_length=1, max_length=120)
    correo: EmailStr
    contrasena: str = Field(min_length=8)
    rol: Rol = Rol.aduanero


class UsuarioActualizar(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    nombre: str | None = Field(default=None, min_length=1, max_length=120)
    rol: Rol | None = None
    activo: bool | None = None
