# Importar los modelos aquí los registra en Base.metadata antes de crear las tablas.
from app.models.analisis import Analisis, EstadoAnalisis
from app.models.evento import EventoAnalisis
from app.models.usuario import Rol, Usuario

__all__ = ["Analisis", "EstadoAnalisis", "EventoAnalisis", "Rol", "Usuario"]
