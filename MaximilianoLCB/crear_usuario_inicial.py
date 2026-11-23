"""Ejecutar una sola vez: crea el departamento inicial, un empleado y su usuario ADMINISTRADOR."""
from getpass import getpass

from excepciones import ErrorEcoTech
from modelos.departamento import Departamento
from modelos.empleado import Empleado
from modelos.rol import Rol
from modelos.usuario import Usuario
from repositorios.departamento_repo import DepartamentoRepositorio
from repositorios.empleado_repo import EmpleadoRepositorio
from repositorios.usuario_repo import UsuarioRepositorio
from servicios.validador import Validador
from ui import pedir, pedir_decimal, pedir_fecha


def main():
    print("== Creación del administrador inicial ==")
    nombre = pedir("Nombre completo: ", lambda v: 2 <= len(Validador.sanitizar_texto(v)) <= 100)
    direccion = pedir("Dirección: ", lambda v: 5 <= len(Validador.sanitizar_texto(v)) <= 200)
    telefono = pedir("Teléfono: ", Validador.validar_telefono, error="Teléfono inválido.")
    correo = pedir("Correo: ", Validador.validar_correo, error="Correo inválido.")
    fecha = pedir_fecha("Inicio de contrato (AAAA-MM-DD): ")
    salario = pedir_decimal("Salario (CLP): ")
    usuario = pedir("Nombre de usuario: ", Validador.validar_nombre_usuario,
                    error="4 a 30 caracteres: letras, números, _ o .")
    while True:
        clave = getpass("Contraseña (8+ caracteres, mayúscula, minúscula y número): ")
        if Validador.validar_contrasena(clave) and clave == getpass("Repita la contraseña: "):
            break
        print("Contraseña inválida o no coincide.")

    deptos, emps, usuarios = DepartamentoRepositorio(), EmpleadoRepositorio(), UsuarioRepositorio()
    depto = Departamento("Administración")
    deptos.crear(depto, "setup")
    empleado = Empleado(nombre, direccion, telefono, correo, fecha, salario)
    emps.crear(empleado, depto.id)
    deptos.asignar_gerente(depto.id, empleado.id_empleado, "setup")
    usuarios.crear(Usuario.nuevo(usuario, clave, Rol.ADMINISTRADOR, empleado.id_empleado))
    print("Administrador creado. Ya puede ejecutar: python main.py")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, ErrorEcoTech) as e:
        print(f"No se pudo completar: {e}")
