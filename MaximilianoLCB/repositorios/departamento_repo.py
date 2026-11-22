from modelos.departamento import Departamento
from repositorios.base import RepositorioBase


class DepartamentoRepositorio(RepositorioBase):
    def crear(self, depto: Departamento, usuario: str) -> int:
        id_gerente = depto.gerente.id_empleado if depto.gerente else None
        depto.id = self._insertar(
            "INSERT INTO departamento (nombre, id_gerente, modificado_por) VALUES (:n, :g, :u)",
            {"n": depto.nombre, "g": id_gerente, "u": usuario}, "id_departamento")
        return depto.id

    def listar(self) -> list[tuple]:
        """Retorna (id, nombre, id_gerente)."""
        return self._consultar("SELECT id_departamento, nombre, id_gerente FROM departamento ORDER BY nombre")

    def asignar_gerente(self, id_departamento: int, id_gerente: int, usuario: str) -> bool:
        return self._ejecutar(
            "UPDATE departamento SET id_gerente = :g, fecha_modificacion = SYSDATE, modificado_por = :u "
            "WHERE id_departamento = :i", {"g": id_gerente, "u": usuario, "i": id_departamento}) > 0

    def eliminar(self, id_departamento: int) -> bool:
        return self._ejecutar("DELETE FROM departamento WHERE id_departamento = :i",
                              {"i": id_departamento}) > 0
