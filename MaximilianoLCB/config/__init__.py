"""Configuración central. Lee las credenciales desde el archivo .env."""
import os

from dotenv import load_dotenv

load_dotenv()

# Base de datos Oracle
ORACLE_USER = os.getenv("DB_USER")
ORACLE_PASSWORD = os.getenv("DB_PASS")
ORACLE_DSN = os.getenv("DB_DSN")

# Clave Fernet para cifrar datos sensibles (salarios)
FERNET_KEY = os.getenv("ECOTECH_FERNET_KEY")

# Parámetros de la aplicación
MAX_INTENTOS_LOGIN = 3
CARPETA_SALIDAS = "salidas"
HTTP_TIMEOUT = 8
