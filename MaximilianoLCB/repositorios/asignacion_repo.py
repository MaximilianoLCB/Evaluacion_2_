from datetime import date

from modelos.asignacion import Asignacion
from repositorios.base import RepositorioBase


class AsignacionRepositorio(RepositorioBase):
    def crear(self, asignacion: Asignacion, usuario: str) -> int:
        asignacion.id = self._insertar(
            "INSERT INTO asignacion (id_empleado, id_proyecto, fecha_asignacion, estado, modificado_por) "
            "VALUES (:e, :p, :f, 'ACTIVA', :u)",
            {"e": asignacion.get_empleado().id_empleado, "p": asignacion.get_proyecto().id,
             "f": asignacion.fecha_asignacion, "u": usuario}, "id_asignacion")
        return asignacion.id

    def finalizar(self, id_empleado: int, id_proyecto: int, fecha: date, usuario: str) -> bool:
        return self._ejecutar(
            "UPDATE asignacion SET estado = 'FINALIZADA', fecha_desasignacion = :f, "
            "fecha_modificacion = SYSDATE, modificado_por = :u "
            "WHERE id_empleado = :e AND id_proyecto = :p AND estado = 'ACTIVA'",
            {"f": fecha, "u": usuario, "e": id_empleado, "p": id_proyecto}) > 0

    def existe_activa(self, id_empleado: int, id_proyecto: int) -> bool:
        filas = self._consultar(
            "SELECT 1 FROM asignacion WHERE id_empleado = :e AND id_proyecto = :p AND estado = 'ACTIVA'",
            {"e": id_empleado, "p": id_proyecto})
        return bool(filas)

    def listar_proyectos_activos(self, id_empleado: int) -> list[int]:
        filas = self._consultar("SELECT id_proyecto FROM asignacion WHERE id_empleado = :e AND estado = 'ACTIVA'",
                                {"e": id_empleado})
        return [f[0] for f in filas]
