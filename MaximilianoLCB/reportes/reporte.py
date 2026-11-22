from abc import ABC, abstractmethod
from datetime import date, datetime


class Reporte(ABC):
    def __init__(self, titulo: str):
        if type(self) is Reporte:
            raise TypeError("Reporte es abstracta y no se puede instanciar.")
        self._titulo = titulo
        self._fecha_generacion = datetime.now()
        self._datos: list = []

    @property
    def titulo(self) -> str:
        return self._titulo

    @property
    def fecha_generacion(self) -> datetime:
        return self._fecha_generacion

    @abstractmethod
    def generar(self) -> None:
        """Llena self._datos; la primera fila corresponde a los encabezados."""

    def get_datos(self) -> list:
        return list(self._datos)

    def exportar(self, exportador) -> str:
        """Dependencia: el reporte usa un Exportador (PDF o Excel) sin conocer su formato."""
        self.generar()
        return exportador.exportar(self)


class ReporteHoras(Reporte):
    def __init__(self, empleado, fecha_desde: date, fecha_hasta: date):
        super().__init__(f"Horas de {empleado.nombre}")
        self._empleado = empleado
        self._desde = fecha_desde
        self._hasta = fecha_hasta

    def generar(self) -> None:
        self._datos = [["Fecha", "Proyecto", "Horas", "Tareas"]]
        for r in self._empleado.registros_horas:
            if self._desde <= r.fecha <= self._hasta:
                self._datos.append([r.fecha.isoformat(), r.proyecto.nombre, r.cantidad_horas, r.descripcion_tareas])


class ReporteProyecto(Reporte):
    def __init__(self, proyecto, registros: list):
        super().__init__(f"Proyecto {proyecto.nombre}")
        self._proyecto = proyecto
        self._registros = registros

    def generar(self) -> None:
        self._datos = [["Empleado", "Fecha", "Horas", "Tareas"]]
        for r in self._registros:
            self._datos.append([r.empleado.nombre, r.fecha.isoformat(), r.cantidad_horas, r.descripcion_tareas])
        self._datos.append(["TOTAL", "", self._proyecto.calcular_horas_totales(), ""])
