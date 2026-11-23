"""Cifrado reversible (Fernet) para datos sensibles y hash con sal (scrypt) para contraseñas."""
import hashlib
import hmac
import os

from cryptography.fernet import Fernet, InvalidToken

import config
from excepciones import ErrorConfiguracion


class ServicioCifrado:
    def __init__(self):
        if not config.FERNET_KEY:
            raise ErrorConfiguracion("Falta la clave de cifrado (ECOTECH_FERNET_KEY).")
        try:
            self._fernet = Fernet(config.FERNET_KEY.encode())
        except (ValueError, TypeError):
            raise ErrorConfiguracion("La clave de cifrado configurada no es válida.") from None

    def cifrar(self, dato: str) -> str:
        return self._fernet.encrypt(dato.encode()).decode()

    def descifrar(self, dato: str) -> str:
        try:
            return self._fernet.decrypt(dato.encode()).decode()
        except InvalidToken:
            raise ErrorConfiguracion("No fue posible descifrar el dato almacenado.") from None

    @staticmethod
    def generar_salt() -> str:
        return os.urandom(16).hex()

    def generar_hash(self, contrasena: str, salt: str) -> str:
        return hashlib.scrypt(contrasena.encode(), salt=bytes.fromhex(salt),
                              n=2 ** 14, r=8, p=1, dklen=32).hex()

    def verificar_hash(self, contrasena: str, hash_guardado: str, salt: str) -> bool:
        return hmac.compare_digest(self.generar_hash(contrasena, salt), hash_guardado)


_instancia = None


def obtener_servicio_cifrado() -> ServicioCifrado:
    global _instancia
    if _instancia is None:
        _instancia = ServicioCifrado()
    return _instancia
