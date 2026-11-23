from datetime import date

from .entidad_auditable import EntidadAuditable
from servicios.validador import Validador

class RegistroHoras(EntidadAuditable):
    def __init__(self, fecha, cantidad_horas, descripcion_tareas, empleado, proyecto, id=None):
        super().__init__(id)
        if not Validador.validar_fecha(fecha):
            raise ValueError("Fecha inválida.")
        if not Validador.validar_horas(cantidad_horas):
            raise ValueError("Las horas deben ser mayores que 0 y no superar 24.")
        descripcion = Validador.sanitizar_texto(descripcion_tareas)
        if not 3 <= len(descripcion) <= 500:
            raise ValueError("La descripción de tareas debe tener entre 3 y 500 caracteres.")
        self._fecha = fecha.date() if hasattr(fecha, "date") else fecha
        self._cantidad_horas = float(cantidad_horas)
        self._descripcion_tareas = descripcion
        self._empleado = empleado
        self._proyecto = proyecto

    @property
    def fecha(self) -> date:
        return self._fecha

    @property
    def cantidad_horas(self) -> float:
        return self._cantidad_horas

    @property
    def descripcion_tareas(self) -> str:
        return self._descripcion_tareas

    @property
    def empleado(self):
        return self._empleado

    @property
    def proyecto(self):
        return self._proyecto

    def validar_horas(self) -> bool:
        return Validador.validar_horas(self._cantidad_horas)
