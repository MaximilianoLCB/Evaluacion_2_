import os
import re
from abc import ABC, abstractmethod

import config


def _nombre_archivo(titulo: str, extension: str) -> str:
    base = re.sub(r"[^A-Za-z0-9_-]+", "_", titulo).strip("_") or "reporte"
    os.makedirs(config.CARPETA_SALIDAS, exist_ok=True)
    return os.path.join(config.CARPETA_SALIDAS, f"{base}.{extension}")


def _seguro(valor):
    """Evita inyección de fórmulas al abrir el archivo en Excel."""
    if isinstance(valor, str) and valor[:1] in ("=", "+", "-", "@"):
        return "'" + valor
    return valor


class Exportador(ABC):
    @abstractmethod
    def exportar(self, reporte) -> str:
        """Genera el archivo y retorna su ruta."""


class ExportadorExcel(Exportador):
    def exportar(self, reporte) -> str:
        from openpyxl import Workbook
        libro = Workbook()
        hoja = libro.active
        hoja.title = "Reporte"
        hoja.append([reporte.titulo])
        for fila in reporte.get_datos():
            hoja.append([_seguro(c) for c in fila])
        ruta = _nombre_archivo(reporte.titulo, "xlsx")
        libro.save(ruta)
        return ruta


class ExportadorPDF(Exportador):
    def exportar(self, reporte) -> str:
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
        ruta = _nombre_archivo(reporte.titulo, "pdf")
        pdf = canvas.Canvas(ruta, pagesize=A4)
        ancho, alto = A4
        y = alto - 50
        pdf.setFont("Helvetica-Bold", 14)
        pdf.drawString(40, y, reporte.titulo)
        pdf.setFont("Helvetica", 9)
        y -= 20
        pdf.drawString(40, y, f"Generado: {reporte.fecha_generacion:%Y-%m-%d %H:%M}")
        y -= 25
        for fila in reporte.get_datos():
            linea = " | ".join(str(c) for c in fila)[:120]
            if y < 50:
                pdf.showPage()
                pdf.setFont("Helvetica", 9)
                y = alto - 50
            pdf.drawString(40, y, linea)
            y -= 14
        pdf.save()
        return ruta
