from datetime import UTC
from decimal import Decimal

import pytest
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError

from app.models import Analisis, EstadoAnalisis, Rol, Usuario


def nuevo_usuario(correo="ana@seva.mx", rol=Rol.aduanero) -> Usuario:
    return Usuario(nombre="Ana", correo=correo, hash_contrasena="hash", rol=rol)


def test_crea_usuario_con_valores_por_defecto(sesion):
    usuario = nuevo_usuario()
    sesion.add(usuario)
    sesion.commit()

    assert usuario.id is not None
    assert usuario.activo is True
    assert usuario.creado_en is not None


def test_las_fechas_vuelven_en_utc(sesion):
    sesion.add(nuevo_usuario())
    sesion.commit()
    sesion.expunge_all()

    usuario = sesion.scalars(select(Usuario)).one()
    assert usuario.creado_en.tzinfo is UTC


def test_el_correo_es_unico(sesion):
    sesion.add_all([nuevo_usuario(), nuevo_usuario()])

    with pytest.raises(IntegrityError):
        sesion.commit()


def test_guarda_un_analisis_con_su_usuario(sesion):
    usuario = nuevo_usuario()
    analisis = Analisis(
        usuario=usuario,
        entrada={"factura": {"precio_total": "4821.00"}, "respuestas": {}},
        resultado={"metodo_sugerido": 1},
        metodo_sugerido=1,
        valor_aduana_mxn=Decimal("127731.5000"),
        version_base="0.1.0",
    )
    sesion.add(analisis)
    sesion.commit()
    sesion.expunge_all()

    guardado = sesion.scalars(select(Analisis)).one()
    assert guardado.estado == EstadoAnalisis.borrador
    assert guardado.usuario.correo == "ana@seva.mx"
    assert guardado.entrada["factura"]["precio_total"] == "4821.00"
    assert guardado.valor_aduana_mxn == Decimal("127731.5000")


def test_los_montos_se_guardan_como_texto_exacto(sesion):
    sesion.add(
        Analisis(
            usuario=nuevo_usuario(),
            entrada={},
            valor_aduana_mxn=Decimal("0.1") + Decimal("0.2"),
            version_base="0.1.0",
        )
    )
    sesion.commit()

    crudo = sesion.execute(text("SELECT valor_aduana_mxn FROM analisis")).scalar_one()
    assert crudo == "0.3"


def test_los_montos_rechazan_float(sesion):
    sesion.add(
        Analisis(usuario=nuevo_usuario(), entrada={}, valor_aduana_mxn=0.3, version_base="0.1.0")
    )

    with pytest.raises(Exception, match="solo acepta Decimal"):
        sesion.commit()


def test_la_app_crea_las_tablas_al_arrancar(client):
    with client.app.state.sesiones() as sesion:
        assert sesion.scalars(select(Usuario)).all() == []
