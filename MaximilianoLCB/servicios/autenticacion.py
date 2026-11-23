from excepciones import ErrorPermiso
from modelos.usuario import Usuario
from repositorios.usuario_repo import UsuarioRepositorio
from servicios.validador import Validador


class ServicioAutenticacion:
    def __init__(self, repo_usuario: UsuarioRepositorio | None = None):
        self._repo = repo_usuario or UsuarioRepositorio()
        self._usuario_actual: Usuario | None = None

    @property
    def usuario_actual(self) -> Usuario | None:
        return self._usuario_actual

    def iniciar_sesion(self, nombre_usuario: str, contrasena: str) -> bool:
        """Mismo resultado (False) para usuario inexistente, bloqueado o clave incorrecta:
        no se revela cuál fue el motivo."""
        if not Validador.validar_nombre_usuario(nombre_usuario) or not contrasena:
            return False
        usuario = self._repo.obtener_por_nombre(nombre_usuario)
        if usuario is None or usuario.bloqueado:
            return False
        correcta = usuario.autenticar(contrasena)
        self._repo.actualizar_estado_acceso(usuario)
        if correcta:
            self._usuario_actual = usuario
        return correcta

    def cerrar_sesion(self) -> None:
        self._usuario_actual = None

    def verificar_permiso(self, accion: str) -> bool:
        return self._usuario_actual is not None and self._usuario_actual.tiene_permiso(accion)

    def exigir_permiso(self, accion: str) -> None:
        if not self.verificar_permiso(accion):
            raise ErrorPermiso("No tiene permisos para realizar esta acción.")
