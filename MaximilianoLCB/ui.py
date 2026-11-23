"""Funciones de lectura de datos por consola con validación (el programa no se detiene por entradas erróneas)."""
from datetime import date, datetime


def pedir(mensaje, validar=None, convertir=str, error="Valor inválido."):
    while True:
        bruto = input(mensaje).strip()
        try:
            valor = convertir(bruto)
        except (ValueError, TypeError):
            print(error)
            continue
        if validar is None or validar(valor):
            return valor
        print(error)


def pedir_entero(mensaje):
    return pedir(mensaje, lambda v: v > 0, int, "Ingrese un número entero positivo.")


def pedir_decimal(mensaje):
    return pedir(mensaje, lambda v: v > 0, lambda s: float(s.replace(",", ".")), "Ingrese un número mayor que 0.")


def pedir_fecha(mensaje, permitir_vacio=False):
    def _convertir(s):
        if permitir_vacio and not s:
            return date.today()
        return datetime.strptime(s, "%Y-%m-%d").date()
    return pedir(mensaje, None, _convertir, "Use el formato AAAA-MM-DD.")
