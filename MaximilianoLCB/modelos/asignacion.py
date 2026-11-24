from datetime import date

from modelos.entidad_auditable import EntidadAuditable
from modelos.estado_asignacion import EstadoAsignacion


class Asignacion(EntidadAuditable):
    
    def __init__(self, empleado, proyecto, fecha_asignacion: date, id=None):
        super().__init__(id) 
        self._empleado = empleado 
        self._proyecto = proyecto
        self._fecha_asignacion = fecha_asignacion
        self._fecha_desasignacion = None
        self._estado = EstadoAsignacion.ACTIVA

    @property
    def fecha_asignacion(self):
        return self._fecha_asignacion

    @property
    def fecha_desasignacion(self):
        return self._fecha_desasignacion

    @property
    def estado(self) -> EstadoAsignacion:
        return self._estado

    def activar(self) -> None:
        self._estado = EstadoAsignacion.ACTIVA
        self._fecha_desasignacion = None

    def desasignar(self, fecha_desasignacion: date) -> None:
        if fecha_desasignacion < self._fecha_asignacion:
            raise ValueError("La desasignación no puede ser anterior a la asignación.")
        self._estado = EstadoAsignacion.FINALIZADA
        self._fecha_desasignacion = fecha_desasignacion

    def esta_activa(self) -> bool:
        return self._estado is EstadoAsignacion.ACTIVA

    def get_empleado(self):
        return self._empleado

    def get_proyecto(self):
        return self._proyecto
