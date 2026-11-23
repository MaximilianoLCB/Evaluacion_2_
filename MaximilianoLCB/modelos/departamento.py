from modelos.entidad_auditable import EntidadAuditable
from servicios.validador import Validador

class Departamento(EntidadAuditable):
    def __init__(self, nombre, gerente=None, id=None):
        super().__init__(id)
        nombre = Validador.sanitizar_texto(nombre)
        if not 2 <= len(nombre) <= 100:
            raise ValueError("El nombre del departamento debe tener entre 2 y 100 caracteres.")
        self._nombre = nombre
        self._gerente = gerente
        self._empleados: list = []

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def gerente(self):
        return self._gerente

    def set_gerente(self, gerente) -> None:
        self._gerente = gerente

    def agregar_empleado(self, empleado) -> None:
        anterior = empleado.departamento
        if anterior is not None and anterior is not self:
            anterior.eliminar_empleado(empleado)
        if empleado not in self._empleados:
            self._empleados.append(empleado)
        empleado.asignar_a_departamento(self)

    def eliminar_empleado(self, empleado) -> None:
        if empleado in self._empleados:
            self._empleados.remove(empleado)

    def listar_empleados(self) -> list:
        return list(self._empleados)
