from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.seguridad import hash_ficticio, hashear_contrasena, verificar_contrasena
from app.models import Rol, Usuario

LONGITUD_MINIMA_CONTRASENA = 8


class CorreoDuplicado(ValueError):
    pass


class ContrasenaInvalida(ValueError):
    pass


def normalizar_correo(correo: str) -> str:
    return correo.strip().lower()


def buscar_por_correo(sesion: Session, correo: str) -> Usuario | None:
    return sesion.scalars(
        select(Usuario).where(Usuario.correo == normalizar_correo(correo))
    ).first()


def autenticar(sesion: Session, correo: str, contrasena: str) -> Usuario | None:
    """Devuelve el usuario si la contraseña es correcta, esté activo o no."""
    usuario = buscar_por_correo(sesion, correo)
    if usuario is None:
        verificar_contrasena(hash_ficticio(), contrasena)
        return None
    if not verificar_contrasena(usuario.hash_contrasena, contrasena):
        return None
    return usuario


def crear_usuario(sesion: Session, nombre: str, correo: str, contrasena: str, rol: Rol) -> Usuario:
    if len(contrasena) < LONGITUD_MINIMA_CONTRASENA:
        raise ContrasenaInvalida(
            f"La contraseña debe tener al menos {LONGITUD_MINIMA_CONTRASENA} caracteres."
        )
    if buscar_por_correo(sesion, correo) is not None:
        raise CorreoDuplicado(f"Ya existe un usuario con el correo {normalizar_correo(correo)}.")
    usuario = Usuario(
        nombre=nombre.strip(),
        correo=normalizar_correo(correo),
        hash_contrasena=hashear_contrasena(contrasena),
        rol=rol,
    )
    sesion.add(usuario)
    sesion.commit()
    return usuario
