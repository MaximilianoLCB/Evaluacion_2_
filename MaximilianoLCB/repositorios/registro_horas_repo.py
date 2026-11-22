from modelos.registro_horas import RegistroHoras
from repositorios.base import RepositorioBase


class RegistroHorasRepositorio(RepositorioBase):
    def crear(self, registro: RegistroHoras, usuario: str) -> int:
        registro.id = self._insertar(
            "INSERT INTO registro_horas (id_empleado, id_proyecto, fecha, cantidad_horas, "
            "descripcion_tareas, modificado_por) VALUES (:e, :p, :f, :h, :d, :u)",
            {"e": registro.empleado.id_empleado, "p": registro.proyecto.id, "f": registro.fecha,
             "h": registro.cantidad_horas, "d": registro.descripcion_tareas, "u": usuario},
            "id_registro")
        return registro.id

    def cargar_por_empleado(self, empleado, proyectos: dict) -> list[RegistroHoras]:
        """proyectos: {id_proyecto: Proyecto}. Carga los registros dentro del objeto Empleado."""
        filas = self._consultar(
            "SELECT id_registro, id_proyecto, fecha, cantidad_horas, descripcion_tareas "
            "FROM registro_horas WHERE id_empleado = :e ORDER BY fecha", {"e": empleado.id_empleado})
        registros = []
        for id_r, id_p, fecha, horas, desc in filas:
            if id_p in proyectos:
                r = RegistroHoras(fecha.date(), float(horas), desc, empleado, proyectos[id_p], id=id_r)
                empleado._registros_horas.append(r)
                proyectos[id_p].registrar_horas(r)
                registros.append(r)
        return registros

    def cargar_por_proyecto(self, proyecto, empleados: dict) -> list[RegistroHoras]:
        """empleados: {id_empleado: Empleado}."""
        filas = self._consultar(
            "SELECT id_registro, id_empleado, fecha, cantidad_horas, descripcion_tareas "
            "FROM registro_horas WHERE id_proyecto = :p ORDER BY fecha", {"p": proyecto.id})
        registros = []
        for id_r, id_e, fecha, horas, desc in filas:
            if id_e in empleados:
                r = RegistroHoras(fecha.date(), float(horas), desc, empleados[id_e], proyecto, id=id_r)
                proyecto.registrar_horas(r)
                registros.append(r)
        return registros
