from abc import ABC
from datetime import datetime


class EntidadAuditable(ABC):
    

    def __init__(self, id=None):
        if type(self) is EntidadAuditable:
            raise TypeError("EntidadAuditable es abstracta y no se puede instanciar.")
        self._id = id
        self._fecha_creacion = datetime.now()
        self._fecha_modificacion = None
        self._modificado_por = None

    @property
    def id(self):
        return self._id

    @id.setter
    def id(self, valor):
        self._id = valor

    @property
    def fecha_modificacion(self):
        return self._fecha_modificacion

    @property
    def modificado_por(self):
        return self._modificado_por

    def registrar_modificacion(self, usuario: str) -> None:
        self._fecha_modificacion = datetime.now()
        self._modificado_por = usuario
