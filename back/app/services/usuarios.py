from pydantic import EmailStr, TypeAdapter, ValidationError
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.seguridad import hash_ficticio, hashear_contrasena, verificar_contrasena
from app.models import Analisis, Rol, Usuario

LONGITUD_MINIMA_CONTRASENA = 8

# La misma validación que aplica la API al iniciar sesión.
_validador_correo = TypeAdapter(EmailStr)


class CorreoDuplicado(ValueError):
    pass


class ContrasenaInvalida(ValueError):
    pass


class CorreoInvalido(ValueError):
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
    try:
        _validador_correo.validate_python(normalizar_correo(correo))
    except ValidationError as error:
        raise CorreoInvalido(f"El correo {correo.strip()} no es válido.") from error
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


class UsuarioNoEncontrado(LookupError):
    pass


class CambioPropioNoPermitido(ValueError):
    pass


def listar_usuarios(sesion: Session) -> list[Usuario]:
    return list(sesion.scalars(select(Usuario).order_by(Usuario.nombre, Usuario.id)))


def valoraciones_por_usuario(sesion: Session) -> dict[int, int]:
    """Usuario → número de valoraciones que ha creado (borradores y concluidas)."""
    return dict(
        sesion.execute(
            select(Analisis.usuario_id, func.count()).group_by(Analisis.usuario_id)
        ).all()
    )


def actualizar_usuario(
    sesion: Session,
    admin: Usuario,
    usuario_id: int,
    nombre: str | None = None,
    rol: Rol | None = None,
    activo: bool | None = None,
) -> Usuario:
    usuario = sesion.get(Usuario, usuario_id)
    if usuario is None:
        raise UsuarioNoEncontrado(usuario_id)
    # Evita que el sistema se quede sin quien administre.
    if usuario.id == admin.id and (activo is False or (rol is not None and rol != Rol.admin)):
        raise CambioPropioNoPermitido(
            "No puedes desactivar tu propio usuario ni quitarte el rol de administrador."
        )
    if nombre is not None:
        usuario.nombre = nombre
    if rol is not None:
        usuario.rol = rol
    if activo is not None:
        usuario.activo = activo
    sesion.commit()
    return usuario
