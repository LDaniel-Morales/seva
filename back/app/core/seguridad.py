"""Hash de contraseñas (Argon2) y tokens de acceso (JWT)."""

from datetime import UTC, datetime, timedelta
from functools import lru_cache
from typing import Any

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

ALGORITMO_JWT = "HS256"
LONGITUD_MINIMA_SECRETO = 32

_hasher = PasswordHasher()


def hashear_contrasena(contrasena: str) -> str:
    return _hasher.hash(contrasena)


def verificar_contrasena(hash_contrasena: str, contrasena: str) -> bool:
    try:
        return _hasher.verify(hash_contrasena, contrasena)
    except (VerificationError, InvalidHashError):
        return False


@lru_cache
def hash_ficticio() -> str:
    """Hash para comparar cuando el correo no existe: el tiempo de respuesta no lo delata."""
    return hashear_contrasena("contrasena-ficticia-de-referencia")


def crear_token(usuario_id: int, rol: str, secreto: str, minutos: int) -> str:
    ahora = datetime.now(UTC)
    contenido = {
        "sub": str(usuario_id),
        "rol": rol,
        "iat": ahora,
        "exp": ahora + timedelta(minutes=minutos),
    }
    return jwt.encode(contenido, secreto, algorithm=ALGORITMO_JWT)


def leer_token(token: str, secreto: str) -> dict[str, Any]:
    """Lanza jwt.InvalidTokenError si el token es inválido o ya expiró."""
    return jwt.decode(token, secreto, algorithms=[ALGORITMO_JWT], options={"require": ["exp"]})
