from modelos.rol import Rol
from modelos.usuario import Usuario
from repositorios.base import RepositorioBase


class UsuarioRepositorio(RepositorioBase):
    def crear(self, usuario: Usuario) -> int:
        usuario.id_usuario = self._insertar(
            "INSERT INTO usuario (id_empleado, nombre_usuario, hash_contrasena, salt, rol) "
            "VALUES (:e, :n, :h, :s, :r)",
            {"e": usuario.id_empleado, "n": usuario.nombre_usuario, "h": usuario.hash_contrasena,
             "s": usuario.salt, "r": usuario.rol.value}, "id_usuario")
        return usuario.id_usuario

    def obtener_por_nombre(self, nombre_usuario: str) -> Usuario | None:
        filas = self._consultar(
            "SELECT id_usuario, id_empleado, nombre_usuario, hash_contrasena, salt, "
            "intentos_fallidos, bloqueado, rol FROM usuario WHERE nombre_usuario = :n",
            {"n": nombre_usuario})
        if not filas:
            return None
        id_u, id_e, nombre, hash_c, salt, intentos, bloqueado, rol = filas[0]
        return Usuario(nombre, hash_c, salt, Rol(rol), id_e, int(intentos), bool(bloqueado), id_u)

    def actualizar_estado_acceso(self, usuario: Usuario) -> None:
        self._ejecutar("UPDATE usuario SET intentos_fallidos = :i, bloqueado = :b WHERE id_usuario = :u",
                       {"i": usuario.intentos_fallidos, "b": int(usuario.bloqueado), "u": usuario.id_usuario})

    def actualizar_contrasena(self, usuario: Usuario) -> None:
        self._ejecutar("UPDATE usuario SET hash_contrasena = :h, salt = :s WHERE id_usuario = :u",
                       {"h": usuario.hash_contrasena, "s": usuario.salt, "u": usuario.id_usuario})
