from modelos.proyecto import Proyecto
from repositorios.base import RepositorioBase


def _a_proyecto(fila) -> Proyecto:
    id_p, nombre, descripcion, fecha = fila
    return Proyecto(nombre, descripcion, fecha.date(), id=id_p)


class ProyectoRepositorio(RepositorioBase):
    def crear(self, proyecto: Proyecto, usuario: str) -> int:
        proyecto.id = self._insertar(
            "INSERT INTO proyecto (nombre, descripcion, fecha_inicio, modificado_por) VALUES (:n, :d, :f, :u)",
            {"n": proyecto.nombre, "d": proyecto.descripcion, "f": proyecto.fecha_inicio, "u": usuario},
            "id_proyecto")
        return proyecto.id

    def obtener(self, id_proyecto: int) -> Proyecto | None:
        filas = self._consultar("SELECT id_proyecto, nombre, descripcion, fecha_inicio FROM proyecto "
                                "WHERE id_proyecto = :i", {"i": id_proyecto})
        return _a_proyecto(filas[0]) if filas else None

    def listar(self) -> list[Proyecto]:
        filas = self._consultar("SELECT id_proyecto, nombre, descripcion, fecha_inicio FROM proyecto ORDER BY nombre")
        return [_a_proyecto(f) for f in filas]

    def actualizar(self, proyecto: Proyecto, usuario: str) -> bool:
        return self._ejecutar(
            "UPDATE proyecto SET nombre = :n, descripcion = :d, fecha_modificacion = SYSDATE, "
            "modificado_por = :u WHERE id_proyecto = :i",
            {"n": proyecto.nombre, "d": proyecto.descripcion, "u": usuario, "i": proyecto.id}) > 0

    def eliminar(self, id_proyecto: int) -> bool:
        return self._ejecutar("DELETE FROM proyecto WHERE id_proyecto = :i", {"i": id_proyecto}) > 0
