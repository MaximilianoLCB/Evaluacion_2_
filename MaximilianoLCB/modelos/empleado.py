from datetime import date

from modelos.asignacion import Asignacion
from modelos.persona import Persona
from modelos.registro_horas import RegistroHoras
from servicios.cifrado import obtener_servicio_cifrado
from servicios.validador import Validador


class Empleado(Persona):
    def __init__(self, nombre, direccion, telefono, correo, fecha_inicio_contrato, salario,
                 id_empleado=None, salario_cifrado=None):
        super().__init__(nombre, direccion, telefono, correo)
        if not Validador.validar_fecha(fecha_inicio_contrato):
            raise ValueError("Fecha de inicio de contrato inválida.")
        self._fecha_inicio_contrato = fecha_inicio_contrato
        self._id_empleado = id_empleado          # lo asigna Oracle (IDENTITY)
        self._departamento = None
        self._asignaciones: list[Asignacion] = []
        self._registros_horas: list[RegistroHoras] = []
        if salario_cifrado is not None:         # carga desde la base de datos
            self._salario_cifrado = salario_cifrado
        else:
            self.salario = salario
    
    # datos personales

    @property
    def id_empleado(self):
        return self._id_empleado

    @id_empleado.setter
    def id_empleado(self, valor):
        self._id_empleado = valor

    @property
    def fecha_inicio_contrato(self) -> date:
        return self._fecha_inicio_contrato

    @property
    def salario_cifrado(self) -> str:
        return self._salario_cifrado

    @property
    def salario(self) -> float:
        return float(obtener_servicio_cifrado().descifrar(self._salario_cifrado))

    @salario.setter
    def salario(self, valor):
        try:
            valor = float(valor)
        except (TypeError, ValueError):
            raise ValueError("El salario debe ser numérico.") from None
        if valor <= 0:
            raise ValueError("El salario debe ser mayor que cero.")
        self._salario_cifrado = obtener_servicio_cifrado().cifrar(str(valor))

    @property
    def departamento(self):
        return self._departamento

    @property
    def asignaciones(self):
        return list(self._asignaciones)

    @property
    def registros_horas(self):
        return list(self._registros_horas)

    # --- comportamiento ---
    def asignar_a_departamento(self, departamento) -> None:
        self._departamento = departamento

    def asignar_a_proyecto(self, proyecto, fecha: date | None = None) -> Asignacion:
        if any(a.get_proyecto() is proyecto and a.esta_activa() for a in self._asignaciones):
            raise ValueError("El empleado ya está asignado a ese proyecto.")
        asignacion = Asignacion(self, proyecto, fecha or date.today())
        self._asignaciones.append(asignacion)
        proyecto.registrar_asignacion(asignacion)
        return asignacion

    def desasignar_de_proyecto(self, proyecto, fecha: date | None = None) -> None:
        for a in self._asignaciones:
            if a.get_proyecto() is proyecto and a.esta_activa():
                a.desasignar(fecha or date.today())
                return
        raise ValueError("El empleado no tiene una asignación activa en ese proyecto.")

    def registrar_horas(self, fecha, cantidad, descripcion, proyecto) -> RegistroHoras:
        if not any(a.get_proyecto() is proyecto and a.esta_activa() for a in self._asignaciones):
            raise ValueError("Solo se pueden registrar horas en proyectos con asignación activa.")
        registro = RegistroHoras(fecha, cantidad, descripcion, self, proyecto)
        self._registros_horas.append(registro)
        proyecto.registrar_horas(registro)
        return registro

    def calcular_horas_totales(self) -> float:
        return float(sum(r.cantidad_horas for r in self._registros_horas))
