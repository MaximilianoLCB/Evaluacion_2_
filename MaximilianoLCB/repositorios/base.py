from repositorios.conexion import conexion


class RepositorioBase:
    """Todas las consultas usan variables bind (:nombre): evita inyección SQL."""

    def _insertar(self, sql: str, params: dict, columna_id: str) -> int:
        with conexion() as con:
            cur = con.cursor()
            nuevo = cur.var(int)
            cur.execute(f"{sql} RETURNING {columna_id} INTO :nuevo_id", {**params, "nuevo_id": nuevo})
            return int(nuevo.getvalue()[0])

    def _ejecutar(self, sql: str, params: dict | None = None) -> int:
        with conexion() as con:
            cur = con.cursor()
            cur.execute(sql, params or {})
            return cur.rowcount

    def _consultar(self, sql: str, params: dict | None = None) -> list:
        with conexion() as con:
            cur = con.cursor()
            cur.execute(sql, params or {})
            return cur.fetchall()
