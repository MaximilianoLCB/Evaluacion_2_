from abc import ABC

from servicios.validador import Validador

class Persona(ABC):

    def __init__(self, nombre, direccion, telefono, correo):
        if type(self) is Persona:
            raise TypeError("Persona es abstracta y no se puede instanciar.")
        self.nombre = nombre
        self.direccion = direccion
        self.telefono = telefono
        self.correo = correo

    @property
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        valor = Validador.sanitizar_texto(valor)
        if not 2 <= len(valor) <= 100:
            raise ValueError("El nombre debe tener entre 2 y 100 caracteres.")
        self._nombre = valor

    @property
    def direccion(self) -> str:
        return self._direccion

    @direccion.setter
    def direccion(self, valor):
        valor = Validador.sanitizar_texto(valor)
        if not 5 <= len(valor) <= 200:
            raise ValueError("La dirección debe tener entre 5 y 200 caracteres.")
        self._direccion = valor

    @property
    def telefono(self) -> str:
        return self._telefono

    @telefono.setter
    def telefono(self, valor):
        if not Validador.validar_telefono(valor):
            raise ValueError("Teléfono inválido (8 a 15 dígitos, puede iniciar con +).")
        self._telefono = valor

    @property
    def correo(self) -> str:
        return self._correo

    @correo.setter
    def correo(self, valor):
        if not Validador.validar_correo(valor):
            raise ValueError("Correo electrónico inválido.")
        self._correo = valor

    def validar_datos(self) -> bool:
        return (Validador.validar_correo(self._correo) and Validador.validar_telefono(self._telefono)
                and len(self._nombre) >= 2)
