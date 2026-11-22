from modelos.empleado import Empleado
from repositorios.base import RepositorioBase

_COLUMNAS = ("id_empleado, nombre, direccion, telefono, correo, fecha_inicio_contrato, "
             "salario_cifrado, id_departamento")


def _a_empleado(fila) -> Empleado:
    id_e, nombre, direccion, telefono, correo, fecha, sal_cif, _ = fila
    return Empleado(nombre, direccion, telefono, correo, fecha.date(), None,
                    id_empleado=id_e, salario_cifrado=sal_cif)


class EmpleadoRepositorio(RepositorioBase):
    def crear(self, empleado: Empleado, id_departamento: int) -> int:
        empleado.id_empleado = self._insertar(
            "INSERT INTO empleado (nombre, direccion, telefono, correo, fecha_inicio_contrato, "
            "salario_cifrado, id_departamento) VALUES (:n, :d, :t, :c, :f, :s, :dep)",
            {"n": empleado.nombre, "d": empleado.direccion, "t": empleado.telefono,
             "c": empleado.correo, "f": empleado.fecha_inicio_contrato,
             "s": empleado.salario_cifrado, "dep": id_departamento}, "id_empleado")
        return empleado.id_empleado

    def obtener(self, id_empleado: int) -> Empleado | None:
        filas = self._consultar(f"SELECT {_COLUMNAS} FROM empleado WHERE id_empleado = :i",
                                {"i": id_empleado})
        return _a_empleado(filas[0]) if filas else None

    def listar(self) -> list[Empleado]:
        return [_a_empleado(f) for f in self._consultar(f"SELECT {_COLUMNAS} FROM empleado ORDER BY nombre")]

    def listar_por_departamento(self, id_departamento: int) -> list[Empleado]:
        filas = self._consultar(f"SELECT {_COLUMNAS} FROM empleado WHERE id_departamento = :d ORDER BY nombre",
                                {"d": id_departamento})
        return [_a_empleado(f) for f in filas]

    def actualizar(self, empleado: Empleado) -> bool:
        return self._ejecutar(
            "UPDATE empleado SET nombre = :n, direccion = :d, telefono = :t, correo = :c, "
            "salario_cifrado = :s WHERE id_empleado = :i",
            {"n": empleado.nombre, "d": empleado.direccion, "t": empleado.telefono,
             "c": empleado.correo, "s": empleado.salario_cifrado, "i": empleado.id_empleado}) > 0

    def trasladar(self, id_empleado: int, id_departamento: int) -> bool:
        return self._ejecutar("UPDATE empleado SET id_departamento = :d WHERE id_empleado = :i",
                              {"d": id_departamento, "i": id_empleado}) > 0

    def eliminar(self, id_empleado: int) -> bool:
        return self._ejecutar("DELETE FROM empleado WHERE id_empleado = :i", {"i": id_empleado}) > 0
