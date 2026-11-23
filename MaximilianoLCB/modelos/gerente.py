from datetime import date

from modelos.empleado import Empleado
from reportes.reporte import ReporteHoras

class Gerente(Empleado):
    def __init__(self, *args, nivel_autorizacion: int = 1, **kwargs):
        super().__init__(*args, **kwargs)
        self._nivel_autorizacion = nivel_autorizacion

    @property
    def nivel_autorizacion(self) -> int:
        return self._nivel_autorizacion

    def aprobar_horas(self, registro) -> None:
        if not registro.validar_horas():
            raise ValueError("No se pueden aprobar horas fuera del rango permitido.")
        registro.registrar_modificacion(self.nombre)

    def asignar_empleado_a_proyecto(self, empleado, proyecto, fecha: date | None = None):
        return empleado.asignar_a_proyecto(proyecto, fecha)

    def generar_reporte_departamento(self, departamento, desde: date, hasta: date) -> list:
        return [ReporteHoras(e, desde, hasta) for e in departamento.listar_empleados()]
