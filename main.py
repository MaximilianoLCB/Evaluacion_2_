"""Sistema de Gestión de EcoTech Solutions – punto de entrada (menú por consola)."""
import logging
from datetime import date
from getpass import getpass

import config
from excepciones import ErrorEcoTech
from modelos.departamento import Departamento
from modelos.empleado import Empleado
from modelos.proyecto import Proyecto
from modelos.rol import Rol
from reportes.exportadores import ExportadorExcel, ExportadorPDF
from reportes.reporte import ReporteHoras, ReporteProyecto
from repositorios.asignacion_repo import AsignacionRepositorio
from repositorios.departamento_repo import DepartamentoRepositorio
from repositorios.empleado_repo import EmpleadoRepositorio
from repositorios.proyecto_repo import ProyectoRepositorio
from repositorios.registro_horas_repo import RegistroHorasRepositorio
from servicios.api_externas import MONEDAS, ServicioClima, ServicioIndicadores
from servicios.autenticacion import ServicioAutenticacion
from servicios.validador import Validador
from ui import pedir, pedir_decimal, pedir_entero, pedir_fecha

logging.basicConfig(filename="ecotech.log", level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("ecotech")


class Aplicacion:
    def __init__(self):
        self.auth = ServicioAutenticacion()
        self.emp_repo = EmpleadoRepositorio()
        self.dep_repo = DepartamentoRepositorio()
        self.pry_repo = ProyectoRepositorio()
        self.asg_repo = AsignacionRepositorio()
        self.reg_repo = RegistroHorasRepositorio()

    # ---------- acceso ----------
    def login(self) -> bool:
        for _ in range(config.MAX_INTENTOS_LOGIN):
            usuario = input("Usuario: ").strip()
            clave = getpass("Contraseña: ")
            if self.auth.iniciar_sesion(usuario, clave):
                print(f"\nBienvenido/a, {usuario} ({self.auth.usuario_actual.rol.value}).")
                return True
            print("Credenciales incorrectas o cuenta bloqueada.")
        return False

    @property
    def _quien(self) -> str:
        return self.auth.usuario_actual.nombre_usuario

    # ---------- empleados ----------
    def menu_empleados(self):
        self.auth.exigir_permiso("empleados.gestionar")
        op = input("\n1) Registrar  2) Listar  3) Actualizar  4) Eliminar  0) Volver: ").strip()
        if op == "1":
            self._registrar_empleado()
        elif op == "2":
            for e in self.emp_repo.listar():
                print(f"[{e.id_empleado}] {e.nombre} | {e.correo} | {e.telefono} | contrato {e.fecha_inicio_contrato}")
        elif op == "3":
            self._actualizar_empleado()
        elif op == "4":
            id_e = pedir_entero("ID del empleado a eliminar: ")
            print("Empleado eliminado." if self.emp_repo.eliminar(id_e) else "No existe ese empleado.")

    def _registrar_empleado(self):
        deptos = self.dep_repo.listar()
        if not deptos:
            print("Primero debe existir al menos un departamento.")
            return
        for d in deptos:
            print(f"  [{d[0]}] {d[1]}")
        id_dep = pedir("ID del departamento: ", lambda v: v in {d[0] for d in deptos}, int, "Departamento inexistente.")
        nombre = pedir("Nombre: ", lambda v: 2 <= len(Validador.sanitizar_texto(v)) <= 100)
        direccion = pedir("Dirección: ", lambda v: 5 <= len(Validador.sanitizar_texto(v)) <= 200)
        telefono = pedir("Teléfono: ", Validador.validar_telefono, error="Teléfono inválido (8 a 15 dígitos).")
        correo = pedir("Correo: ", Validador.validar_correo, error="Correo inválido.")
        fecha = pedir_fecha("Inicio de contrato (AAAA-MM-DD): ")
        salario = pedir_decimal("Salario (CLP): ")
        empleado = Empleado(nombre, direccion, telefono, correo, fecha, salario)
        self.emp_repo.crear(empleado, id_dep)
        print(f"Empleado registrado con ID {empleado.id_empleado}.")

    def _actualizar_empleado(self):
        empleado = self.emp_repo.obtener(pedir_entero("ID del empleado: "))
        if empleado is None:
            print("No existe ese empleado.")
            return
        campo = input("Campo (direccion / telefono / correo / salario): ").strip().lower()
        valor = input("Nuevo valor: ").strip()
        if campo not in ("direccion", "telefono", "correo", "salario"):
            print("Campo no permitido.")
            return
        setattr(empleado, campo, valor)      # los setters validan; ValueError se captura en el menú
        self.emp_repo.actualizar(empleado)
        print("Empleado actualizado.")

    # ---------- departamentos ----------
    def menu_departamentos(self):
        self.auth.exigir_permiso("departamentos.gestionar")
        op = input("\n1) Crear  2) Listar  3) Asignar gerente  4) Eliminar  0) Volver: ").strip()
        if op == "1":
            depto = Departamento(input("Nombre del departamento: "))
            self.dep_repo.crear(depto, self._quien)
            print(f"Departamento creado con ID {depto.id}.")
        elif op == "2":
            for d in self.dep_repo.listar():
                print(f"[{d[0]}] {d[1]} | gerente: {d[2] or 'sin asignar'}")
        elif op == "3":
            id_d = pedir_entero("ID del departamento: ")
            id_g = pedir_entero("ID del empleado gerente: ")
            ok = self.dep_repo.asignar_gerente(id_d, id_g, self._quien)
            print("Gerente asignado." if ok else "No existe ese departamento.")
        elif op == "4":
            ok = self.dep_repo.eliminar(pedir_entero("ID del departamento: "))
            print("Departamento eliminado." if ok else "No existe ese departamento.")

    # ---------- proyectos ----------
    def menu_proyectos(self):
        self.auth.exigir_permiso("proyectos.gestionar")
        op = input("\n1) Crear  2) Listar  3) Actualizar descripción  4) Eliminar  "
                   "5) Asignar empleado  6) Desasignar empleado  0) Volver: ").strip()
        if op == "1":
            proyecto = Proyecto(input("Nombre: "), input("Descripción: "), pedir_fecha("Inicio (AAAA-MM-DD): "))
            self.pry_repo.crear(proyecto, self._quien)
            print(f"Proyecto creado con ID {proyecto.id}.")
        elif op == "2":
            for p in self.pry_repo.listar():
                print(f"[{p.id}] {p.nombre} | inicio {p.fecha_inicio} | {p.descripcion}")
        elif op == "3":
            p = self.pry_repo.obtener(pedir_entero("ID del proyecto: "))
            if p is None:
                print("No existe ese proyecto.")
                return
            actualizado = Proyecto(p.nombre, input("Nueva descripción: "), p.fecha_inicio, id=p.id)
            self.pry_repo.actualizar(actualizado, self._quien)
            print("Proyecto actualizado.")
        elif op == "4":
            ok = self.pry_repo.eliminar(pedir_entero("ID del proyecto: "))
            print("Proyecto eliminado." if ok else "No existe ese proyecto.")
        elif op == "5":
            self._asignar()
        elif op == "6":
            id_e, id_p = pedir_entero("ID empleado: "), pedir_entero("ID proyecto: ")
            ok = self.asg_repo.finalizar(id_e, id_p, date.today(), self._quien)
            print("Empleado desasignado." if ok else "No hay una asignación activa.")

    def _asignar(self):
        empleado = self.emp_repo.obtener(pedir_entero("ID empleado: "))
        proyecto = self.pry_repo.obtener(pedir_entero("ID proyecto: "))
        if empleado is None or proyecto is None:
            print("Empleado o proyecto inexistente.")
            return
        if self.asg_repo.existe_activa(empleado.id_empleado, proyecto.id):
            print("El empleado ya está asignado a ese proyecto.")
            return
        self.asg_repo.crear(empleado.asignar_a_proyecto(proyecto), self._quien)
        print("Empleado asignado al proyecto.")

    # ---------- horas ----------
    def _empleado_con_proyectos(self, id_emp: int):
        """Reconstruye en memoria las asignaciones activas del empleado."""
        empleado = self.emp_repo.obtener(id_emp)
        if empleado is None:
            return None, {}
        proyectos = {}
        for id_p in self.asg_repo.listar_proyectos_activos(id_emp):
            p = self.pry_repo.obtener(id_p)
            empleado.asignar_a_proyecto(p)
            proyectos[id_p] = p
        return empleado, proyectos

    def registrar_horas(self):
        self.auth.exigir_permiso("horas.registrar")
        u = self.auth.usuario_actual
        id_emp = u.id_empleado if u.rol is Rol.EMPLEADO else pedir_entero("ID del empleado: ")
        empleado, proyectos = self._empleado_con_proyectos(id_emp)
        if empleado is None or not proyectos:
            print("El empleado no existe o no tiene proyectos asignados.")
            return
        for p in proyectos.values():
            print(f"  [{p.id}] {p.nombre}")
        id_p = pedir("ID del proyecto: ", lambda v: v in proyectos, int, "Proyecto no asignado.")
        fecha = pedir_fecha("Fecha (AAAA-MM-DD, Enter = hoy): ", permitir_vacio=True)
        horas = pedir("Horas (0 a 24, admite decimales): ", Validador.validar_horas,
                      lambda s: float(s.replace(",", ".")), "Horas inválidas (mayor que 0 y hasta 24).")
        registro = empleado.registrar_horas(fecha, horas, input("Descripción de tareas: "), proyectos[id_p])
        self.reg_repo.crear(registro, self._quien)
        print("Horas registradas.")

    # ---------- servicios externos ----------
    def consultar_clima(self):
        self.auth.exigir_permiso("api.clima")
        c = ServicioClima().obtener_clima(input("Ciudad del proyecto: "))
        print(f"\nClima en {c['ciudad']} ({c['pais']}): {c['estado']}, {c['temperatura_c']} °C, "
              f"humedad {c['humedad_pct']} %")

    def pago_internacional(self):
        self.auth.exigir_permiso("api.pagos")
        empleado = self.emp_repo.obtener(pedir_entero("ID del empleado: "))
        if empleado is None:
            print("No existe ese empleado.")
            return
        moneda = pedir(f"Moneda ({'/'.join(MONEDAS)}): ", lambda v: v.upper() in MONEDAS,
                       lambda s: s.upper(), "Moneda no soportada.")
        r = ServicioIndicadores().convertir_pago(empleado.salario, moneda)
        print(f"\nSalario base: {empleado.salario:,.0f} CLP | 1 {r['moneda']} = {r['tipo_cambio_clp']:,.2f} CLP"
              f"\nPago equivalente: {r['monto_convertido']:,.2f} {r['moneda']}")

    # ---------- informes ----------
    def generar_informe(self):
        self.auth.exigir_permiso("reportes.generar")
        tipo = input("\nInforme: 1) Horas por empleado  2) Horas por proyecto: ").strip()
        formato = input("Formato: 1) PDF  2) Excel: ").strip()
        exportador = ExportadorPDF() if formato == "1" else ExportadorExcel()
        proyectos = {p.id: p for p in self.pry_repo.listar()}
        if tipo == "1":
            empleado = self.emp_repo.obtener(pedir_entero("ID del empleado: "))
            if empleado is None:
                print("No existe ese empleado.")
                return
            desde, hasta = pedir_fecha("Desde (AAAA-MM-DD): "), pedir_fecha("Hasta (AAAA-MM-DD): ")
            self.reg_repo.cargar_por_empleado(empleado, proyectos)
            ruta = ReporteHoras(empleado, desde, hasta).exportar(exportador)
        else:
            proyecto = proyectos.get(pedir_entero("ID del proyecto: "))
            if proyecto is None:
                print("No existe ese proyecto.")
                return
            empleados = {e.id_empleado: e for e in self.emp_repo.listar()}
            registros = self.reg_repo.cargar_por_proyecto(proyecto, empleados)
            ruta = ReporteProyecto(proyecto, registros).exportar(exportador)
        print(f"Informe generado: {ruta}")

    # ---------- bucle principal ----------
    def ejecutar(self):
        if not self.login():
            print("Acceso denegado.")
            return
        opciones = {
            "1": ("Empleados", "empleados.gestionar", self.menu_empleados),
            "2": ("Departamentos", "departamentos.gestionar", self.menu_departamentos),
            "3": ("Proyectos y asignaciones", "proyectos.gestionar", self.menu_proyectos),
            "4": ("Registrar horas", "horas.registrar", self.registrar_horas),
            "5": ("Clima de un proyecto (API)", "api.clima", self.consultar_clima),
            "6": ("Pago en moneda internacional (API)", "api.pagos", self.pago_internacional),
            "7": ("Generar informe PDF/Excel", "reportes.generar", self.generar_informe),
        }
        while True:
            print("\n=== EcoTech Solutions ===")
            disponibles = {k: v for k, v in opciones.items() if self.auth.verificar_permiso(v[1])}
            for k, (nombre, _, _) in disponibles.items():
                print(f"{k}) {nombre}")
            print("0) Cerrar sesión")
            eleccion = input("Opción: ").strip()
            if eleccion == "0":
                self.auth.cerrar_sesion()
                print("Sesión cerrada.")
                return
            if eleccion not in disponibles:
                print("Opción no disponible.")
                continue
            try:
                disponibles[eleccion][2]()
            except (ValueError, ErrorEcoTech) as e:   # mensajes pensados para el usuario
                print(f"Aviso: {e}")
            except Exception:                         # el detalle va al log, no a pantalla
                log.exception("Error inesperado")
                print("Ocurrió un error inesperado. La operación fue cancelada.")


if __name__ == "__main__":
    try:
        Aplicacion().ejecutar()
    except (KeyboardInterrupt, EOFError):
        print("\nPrograma finalizado.")
    except ErrorEcoTech as e:
        print(f"No se pudo iniciar el sistema: {e}")
