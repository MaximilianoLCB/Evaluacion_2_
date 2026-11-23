"""Excepciones propias: sus mensajes son seguros para mostrar al usuario."""


class ErrorEcoTech(Exception):
    pass


class ErrorConfiguracion(ErrorEcoTech):
    pass


class ErrorBaseDatos(ErrorEcoTech):
    pass


class ErrorServicioExterno(ErrorEcoTech):
    pass


class ErrorPermiso(ErrorEcoTech):
    pass
