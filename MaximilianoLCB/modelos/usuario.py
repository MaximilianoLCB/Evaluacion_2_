import config
from .rol import Rol
from servicios.cifrado import obtener_servicio_cifrado
from servicios.validador import Validador

PERMISOS = {
    Rol.ADMINISTRADOR: {"*"},
    Rol.RRHH: {"empleados.gestionar", "departamentos.gestionar", "proyectos.consultar",
               "reportes.generar", "api.pagos"},
    Rol.GERENTE: {"empleados.consultar", "proyectos.gestionar", "horas.registrar",
                  "reportes.generar", "api.clima", "api.pagos"},
    Rol.EMPLEADO: {"horas.registrar", "proyectos.consultar", "api.clima"},
}


class Usuario:
    def __init__(self, nombre_usuario, hash_contrasena, salt, rol: Rol, id_empleado,
                 intentos_fallidos=0, bloqueado=False, id_usuario=None):
        self._nombre_usuario = nombre_usuario
        self._hash_contrasena = hash_contrasena
        self._salt = salt
        self._rol = rol
        self._id_empleado = id_empleado
        self._intentos_fallidos = intentos_fallidos
        self._bloqueado = bloqueado
        self._id_usuario = id_usuario

    @classmethod
    def nuevo(cls, nombre_usuario, contrasena, rol: Rol, id_empleado):
        if not Validador.validar_nombre_usuario(nombre_usuario):
            raise ValueError("Usuario inválido (4 a 30 caracteres: letras, números, _ o .).")
        if not Validador.validar_contrasena(contrasena):
            raise ValueError("La contraseña debe tener 8 a 64 caracteres con mayúscula, minúscula y número.")
        cifrado = obtener_servicio_cifrado()
        salt = cifrado.generar_salt()
        return cls(nombre_usuario, cifrado.generar_hash(contrasena, salt), salt, rol, id_empleado)

    @property
    def id_usuario(self):
        return self._id_usuario

    @id_usuario.setter
    def id_usuario(self, valor):
        self._id_usuario = valor

    @property
    def nombre_usuario(self):
        return self._nombre_usuario

    @property
    def hash_contrasena(self):
        return self._hash_contrasena

    @property
    def salt(self):
        return self._salt

    @property
    def rol(self) -> Rol:
        return self._rol

    @property
    def id_empleado(self):
        return self._id_empleado

    @property
    def intentos_fallidos(self):
        return self._intentos_fallidos

    @property
    def bloqueado(self):
        return self._bloqueado

    def autenticar(self, contrasena: str) -> bool:
        if self._bloqueado:
            return False
        correcta = obtener_servicio_cifrado().verificar_hash(contrasena, self._hash_contrasena, self._salt)
        if correcta:
            self._intentos_fallidos = 0
            return True
        self._intentos_fallidos += 1
        if self._intentos_fallidos >= config.MAX_INTENTOS_LOGIN:
            self.bloquear_cuenta()
        return False

    def cambiar_contrasena(self, actual: str, nueva: str) -> bool:
        if not self.autenticar(actual) or not Validador.validar_contrasena(nueva):
            return False
        cifrado = obtener_servicio_cifrado()
        self._salt = cifrado.generar_salt()
        self._hash_contrasena = cifrado.generar_hash(nueva, self._salt)
        return True

    def bloquear_cuenta(self) -> None:
        self._bloqueado = True

    def tiene_permiso(self, accion: str) -> bool:
        permisos = PERMISOS[self._rol]
        return "*" in permisos or accion in permisos
