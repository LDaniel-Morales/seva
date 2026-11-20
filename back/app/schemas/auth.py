from typing import Literal

from pydantic import BaseModel, EmailStr, Field

from app.schemas.usuario import UsuarioLeer


class LoginEntrada(BaseModel):
    correo: EmailStr
    contrasena: str = Field(min_length=1)


class Token(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    usuario: UsuarioLeer
