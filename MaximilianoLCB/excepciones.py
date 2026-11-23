"""Excepciones"""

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
