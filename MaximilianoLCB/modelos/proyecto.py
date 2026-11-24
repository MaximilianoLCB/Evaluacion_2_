from .entidad_auditable import EntidadAuditable
from servicios.validador import Validador

class Proyecto(EntidadAuditable):
    def __init__(self, nombre, descripcion, fecha_inicio, id=None):
        super().__init__(id)
        nombre = Validador.sanitizar_texto(nombre)
        descripcion = Validador.sanitizar_texto(descripcion or "")
        if not 2 <= len(nombre) <= 100:
            raise ValueError("El nombre del proyecto debe tener entre 2 y 100 caracteres.")
        if len(descripcion) > 500:
            raise ValueError("La descripción no puede superar 500 caracteres.")
        if not Validador.validar_fecha(fecha_inicio):
            raise ValueError("Fecha de inicio inválida.")
        self._nombre = nombre
        self._descripcion = descripcion
        self._fecha_inicio = fecha_inicio
        self._asignaciones: list = []
        self._registros: list = []

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def descripcion(self) -> str:
        return self._descripcion

    @property
    def fecha_inicio(self):
        return self._fecha_inicio

    def registrar_asignacion(self, asignacion) -> None:
        self._asignaciones.append(asignacion)

    def registrar_horas(self, registro) -> None:
        self._registros.append(registro)

    def listar_asignaciones(self) -> list:
        return list(self._asignaciones)

    def listar_empleados_activos(self) -> list:
        return [a.get_empleado() for a in self._asignaciones if a.esta_activa()]

    def calcular_horas_totales(self) -> float:
        return float(sum(r.cantidad_horas for r in self._registros))
