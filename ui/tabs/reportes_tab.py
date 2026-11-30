from datetime import datetime
import tkinter as tk
from tkinter import messagebox, ttk
from analytics.reportes import (
    construir_filas_historial_pagos,
    desglose_recaudacion_por_modalidad,
    resumen_estadias_por_estado,
    total_recaudado_rango,
)
from services.estacionamiento_service import EstacionamientoService


class ReportesTab(ttk.Frame):
    """Pestaña de historial de pagos, estadías y métricas funcionales."""

    def __init__(self, parent: tk.Misc, service: EstacionamientoService) -> None:
        super().__init__(parent, padding=12)
        self.service = service
        self._construir_ui()
        self.refrescar()

    def _construir_ui(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        # Filtro por rango de fechas
        filtro_frame = ttk.LabelFrame(self, text="Recaudación por Rango de Fechas", padding=10)
        filtro_frame.grid(row=0, column=0, sticky="ew", pady=(0, 8))

        hoy_str = datetime.now().strftime("%Y-%m-%d")
        ttk.Label(filtro_frame, text="Desde (YYYY-MM-DD):").grid(row=0, column=0, sticky="w", padx=(0, 4))
        self.entry_desde = ttk.Entry(filtro_frame, width=14)
        self.entry_desde.insert(0, hoy_str)
        self.entry_desde.grid(row=0, column=1, padx=(0, 12))

        ttk.Label(filtro_frame, text="Hasta (YYYY-MM-DD):").grid(row=0, column=2, sticky="w", padx=(0, 4))
        self.entry_hasta = ttk.Entry(filtro_frame, width=14)
        self.entry_hasta.insert(0, hoy_str)
        self.entry_hasta.grid(row=0, column=3, padx=(0, 12))

        ttk.Button(filtro_frame, text="Calcular", command=self.refrescar).grid(
            row=0, column=4, padx=(0, 12)
        )
        self.label_total_rango = ttk.Label(
            filtro_frame,
            text="Total recaudado en rango: $0",
            font=("TkDefaultFont", 10, "bold"),
        )
        self.label_total_rango.grid(row=0, column=5, sticky="w")

        # Resumen por modalidad y estadías
        resumen_frame = ttk.LabelFrame(self, text="Resumen General (Programación Funcional)", padding=10)
        resumen_frame.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        resumen_frame.columnconfigure(0, weight=1)

        self.label_resumen = ttk.Label(resumen_frame, text="", justify="left")
        self.label_resumen.grid(row=0, column=0, sticky="w")

        # Tabla historial de pagos
        tabla_frame = ttk.LabelFrame(self, text="Historial de Pagos", padding=10)
        tabla_frame.grid(row=2, column=0, sticky="nsew")
        tabla_frame.columnconfigure(0, weight=1)
        tabla_frame.rowconfigure(0, weight=1)

        columnas = ("fecha", "patente", "concepto", "modalidad", "monto")
        self.tree_pagos = ttk.Treeview(
            tabla_frame,
            columns=columnas,
            show="headings",
            height=10,
        )
        self.tree_pagos.heading("fecha", text="Fecha Pago")
        self.tree_pagos.heading("patente", text="Patente")
        self.tree_pagos.heading("concepto", text="Concepto")
        self.tree_pagos.heading("modalidad", text="Modalidad")
        self.tree_pagos.heading("monto", text="Monto")

        self.tree_pagos.column("fecha", width=160, anchor="center")
        self.tree_pagos.column("patente", width=120, anchor="center")
        self.tree_pagos.column("concepto", width=160, anchor="center")
        self.tree_pagos.column("modalidad", width=120, anchor="center")
        self.tree_pagos.column("monto", width=130, anchor="e")

        scrollbar = ttk.Scrollbar(tabla_frame, orient="vertical", command=self.tree_pagos.yview)
        self.tree_pagos.configure(yscrollcommand=scrollbar.set)

        self.tree_pagos.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

    def refrescar(self) -> None:
        pagos = self.service.listar_pagos()
        estadias = self.service.listar_todas_estadias()

        try:
            fecha_desde = datetime.strptime(self.entry_desde.get().strip(), "%Y-%m-%d").date()
            fecha_hasta = datetime.strptime(self.entry_hasta.get().strip(), "%Y-%m-%d").date()
            total_rango = total_recaudado_rango(pagos, fecha_desde, fecha_hasta)
            total_rango_fmt = f"${total_rango:,}".replace(",", ".")
            self.label_total_rango.configure(text=f"Total recaudado en rango: {total_rango_fmt}")
        except ValueError as exc:
            messagebox.showerror("Fecha inválida", f"Use el formato YYYY-MM-DD.\n{exc}")
            return

        desglose = desglose_recaudacion_por_modalidad(pagos)
        est_resumen = resumen_estadias_por_estado(estadias)

        def fmt_moneda(valor: int) -> str:
            return f"${valor:,}".replace(",", ".")

        texto_resumen = (
            f"Por Minuto: {desglose['MINUTO']['cantidad']} pagos ({fmt_moneda(desglose['MINUTO']['total'])})  |  "
            f"Diaria: {desglose['DIARIA']['cantidad']} pagos ({fmt_moneda(desglose['DIARIA']['total'])})  |  "
            f"Mensual: {desglose['MENSUAL']['cantidad']} pagos ({fmt_moneda(desglose['MENSUAL']['total'])})\n"
            f"Estadías -> Activas: {est_resumen['activas']} | Finalizadas: {est_resumen['finalizadas']} | Total: {est_resumen['total']}"
        )
        self.label_resumen.configure(text=texto_resumen)

        for item in self.tree_pagos.get_children():
            self.tree_pagos.delete(item)

        for fila in construir_filas_historial_pagos(pagos):
            self.tree_pagos.insert(
                "",
                tk.END,
                values=(
                    fila["fecha"],
                    fila["patente"],
                    fila["concepto"],
                    fila["modalidad"],
                    fila["monto"],
                ),
            )