"""Consumo seguro de APIs externas con requests (clima e indicadores económicos)."""
import logging

import requests

import config
from excepciones import ErrorServicioExterno
from servicios.validador import Validador

log = logging.getLogger(__name__)

URL_GEOCODING = "https://geocoding-api.open-meteo.com/v1/search"
URL_CLIMA = "https://api.open-meteo.com/v1/forecast"
URL_INDICADORES = "https://mindicador.cl/api"

CODIGOS_CLIMA = {0: "Despejado", 1: "Mayormente despejado", 2: "Parcialmente nublado", 3: "Nublado",
                 45: "Niebla", 48: "Niebla", 51: "Llovizna", 53: "Llovizna", 55: "Llovizna",
                 61: "Lluvia ligera", 63: "Lluvia", 65: "Lluvia intensa", 71: "Nieve ligera",
                 73: "Nieve", 75: "Nieve intensa", 80: "Chubascos", 81: "Chubascos",
                 82: "Chubascos fuertes", 95: "Tormenta eléctrica"}
MONEDAS = {"USD": "dolar", "EUR": "euro"}


def _get_json(url: str, params: dict | None = None) -> dict:
    """GET con timeout, control de errores y códigos HTTP.
    El detalle técnico va al log; al usuario solo llegan mensajes genéricos."""
    try:
        resp = requests.get(url, params=params, timeout=config.HTTP_TIMEOUT)
    except requests.exceptions.Timeout:
        log.warning("Timeout consultando %s", url)
        raise ErrorServicioExterno("El servicio externo no respondió a tiempo.") from None
    except requests.exceptions.ConnectionError:
        log.warning("Error de conexión con %s", url)
        raise ErrorServicioExterno("No fue posible conectar con el servicio externo.") from None
    except requests.exceptions.RequestException:
        log.exception("Error inesperado consultando %s", url)
        raise ErrorServicioExterno("Error al consultar el servicio externo.") from None

    if resp.status_code == 200:
        try:
            return resp.json()
        except ValueError:
            raise ErrorServicioExterno("El servicio externo entregó una respuesta inválida.") from None
    log.warning("HTTP %s desde %s", resp.status_code, url)
    if resp.status_code == 404:
        raise ErrorServicioExterno("El recurso solicitado no existe en el servicio externo.")
    if resp.status_code == 429:
        raise ErrorServicioExterno("Demasiadas consultas al servicio externo. Intente más tarde.")
    if resp.status_code >= 500:
        raise ErrorServicioExterno("El servicio externo no está disponible por ahora.")
    raise ErrorServicioExterno("El servicio externo rechazó la solicitud.")


class ServicioClima:
    def obtener_clima(self, ciudad: str) -> dict:
        ciudad = Validador.sanitizar_texto(ciudad)
        if not Validador.validar_lugar(ciudad):
            raise ValueError("Ciudad inválida: use solo letras y espacios.")
        geo = _get_json(URL_GEOCODING, {"name": ciudad, "count": 1, "language": "es", "format": "json"})
        resultados = geo.get("results")
        if not resultados:
            raise ErrorServicioExterno("No se encontró la ciudad indicada.")
        lugar = resultados[0]
        datos = _get_json(URL_CLIMA, {
            "latitude": lugar["latitude"], "longitude": lugar["longitude"], "timezone": "auto",
            "current": "temperature_2m,relative_humidity_2m,weather_code"})
        try:
            actual = datos["current"]
            return {"ciudad": lugar.get("name", ciudad), "pais": lugar.get("country", ""),
                    "temperatura_c": actual["temperature_2m"],
                    "humedad_pct": actual["relative_humidity_2m"],
                    "estado": CODIGOS_CLIMA.get(actual["weather_code"], "Sin descripción")}
        except (KeyError, TypeError):
            raise ErrorServicioExterno("El servicio de clima entregó datos incompletos.") from None


class ServicioIndicadores:
    def obtener_valor_clp(self, moneda: str) -> float:
        moneda = (moneda or "").strip().upper()
        if moneda not in MONEDAS:
            raise ValueError(f"Moneda no soportada. Use una de: {', '.join(MONEDAS)}.")
        datos = _get_json(f"{URL_INDICADORES}/{MONEDAS[moneda]}")
        try:
            return float(datos["serie"][0]["valor"])
        except (KeyError, IndexError, TypeError, ValueError):
            raise ErrorServicioExterno("El servicio de indicadores entregó datos incompletos.") from None

    def convertir_pago(self, monto_clp: float, moneda: str) -> dict:
        if monto_clp <= 0:
            raise ValueError("El monto debe ser mayor que cero.")
        valor = self.obtener_valor_clp(moneda)
        return {"moneda": moneda.upper(), "tipo_cambio_clp": valor,
                "monto_convertido": round(monto_clp / valor, 2)}
