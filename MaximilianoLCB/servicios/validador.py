"""Validación y saneamiento de entradas (dependencia de Persona y RegistroHoras)."""
import re
from datetime import date, datetime

_LETRAS = "A-Za-zÁÉÍÓÚÜÑáéíóúüñ"


class Validador:
    _RE_CORREO = re.compile(r"^[\w.+-]+@[\w-]+(\.[\w-]+)+$")
    _RE_TELEFONO = re.compile(r"^\+?\d{8,15}$")
    _RE_LUGAR = re.compile(rf"^[{_LETRAS} ]{{2,60}}$")
    _RE_USUARIO = re.compile(r"^[A-Za-z0-9_.]{4,30}$")
    _PELIGROSOS = re.compile(r"[<>\"';\\\x00-\x1f]")

    @staticmethod
    def validar_correo(correo) -> bool:
        return isinstance(correo, str) and len(correo) <= 120 and bool(Validador._RE_CORREO.match(correo))

    @staticmethod
    def validar_telefono(telefono) -> bool:
        return isinstance(telefono, str) and bool(Validador._RE_TELEFONO.match(telefono))

    @staticmethod
    def validar_fecha(fecha) -> bool:
        return isinstance(fecha, (date, datetime)) and fecha.year >= 1900

    @staticmethod
    def validar_horas(horas) -> bool:
        """Las horas admiten fracciones y deben estar en el rango (0, 24]."""
        try:
            return 0 < float(horas) <= 24
        except (TypeError, ValueError):
            return False

    @staticmethod
    def sanitizar_texto(texto) -> str:
        """Quita caracteres peligrosos/de control y espacios repetidos."""
        if not isinstance(texto, str):
            return ""
        limpio = Validador._PELIGROSOS.sub("", texto)
        return re.sub(r"\s+", " ", limpio).strip()

    # --- métodos auxiliares usados por login y consultas a APIs ---
    @staticmethod
    def validar_nombre_usuario(nombre) -> bool:
        return isinstance(nombre, str) and bool(Validador._RE_USUARIO.match(nombre))

    @staticmethod
    def validar_contrasena(contrasena) -> bool:
        """Mínimo 8 caracteres, con mayúscula, minúscula y dígito."""
        return (isinstance(contrasena, str) and 8 <= len(contrasena) <= 64
                and re.search(r"[a-z]", contrasena) is not None
                and re.search(r"[A-Z]", contrasena) is not None
                and re.search(r"\d", contrasena) is not None)

    @staticmethod
    def validar_lugar(texto) -> bool:
        """Ciudad o país: solo letras y espacios."""
        return isinstance(texto, str) and bool(Validador._RE_LUGAR.match(texto.strip()))
