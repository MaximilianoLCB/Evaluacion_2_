"""Conexión a Oracle con la librería oficial python-oracledb."""
import logging
from contextlib import contextmanager

import oracledb

import config
from excepciones import ErrorBaseDatos, ErrorConfiguracion

log = logging.getLogger(__name__)

_MENSAJES = {
    1: "Ya existe un registro con esos datos únicos.",
    2291: "El registro referenciado no existe.",
    2292: "No se puede eliminar: existen registros relacionados.",
    2290: "Los datos no cumplen las restricciones definidas.",
}


def _codigo(error: oracledb.Error):
    detalle = error.args[0] if error.args else None
    return getattr(detalle, "code", None)


@contextmanager
def conexion():
    """Entrega una conexión; confirma (commit) al terminar bien y revierte (rollback) ante error."""
    if not (config.ORACLE_USER and config.ORACLE_PASSWORD):
        raise ErrorConfiguracion("Faltan las credenciales de la base de datos (variables de entorno).")
    try:
        con = oracledb.connect(user=config.ORACLE_USER, password=config.ORACLE_PASSWORD,
                               dsn=config.ORACLE_DSN)
    except oracledb.Error as e:
        log.error("No se pudo conectar a Oracle (código %s)", _codigo(e))
        raise ErrorBaseDatos("No fue posible conectar con la base de datos.") from None
    try:
        yield con
        con.commit()
    except oracledb.Error as e:
        con.rollback()
        log.error("Error Oracle: %s", e)
        raise ErrorBaseDatos(_MENSAJES.get(_codigo(e), "Error al operar con la base de datos.")) from None
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()
