from datetime import datetime
import tkinter as tk
from tkinter import messagebox, ttk
from services.estacionamiento_service import EstacionamientoService


class OperacionesTab(ttk.Frame):
    """Pestaña para registrar ingresos, calcular cobros y registrar salidas."""

    def __init__(
        self,
        parent: tk.Misc,
        service: EstacionamientoService,
        on_data_changed: callable,
    ) -> None:
        super().__init__(parent, padding=12)
        self.service = service
        self.on_data_changed = on_data_changed
        self._construir_ui()
        self.refrescar()

    def _construir_ui(self) -> None:
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=1)

        # Ingreso de vehículo
        ingreso_frame = ttk.LabelFrame(self, text="Registrar Ingreso", padding=10)
        ingreso_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 6), pady=(0, 8))

        ttk.Label(ingreso_frame, text="Patente:").grid(row=0, column=0, sticky="w", pady=4)
        self.entry_ingreso_patente = ttk.Entry(ingreso_frame, width=22)
        self.entry_ingreso_patente.grid(row=0, column=1, sticky="ew", pady=4, padx=(6, 0))

        ttk.Label(ingreso_frame, text="Modalidad:").grid(row=1, column=0, sticky="w", pady=4)
        self.combo_modalidad = ttk.Combobox(
            ingreso_frame,
            values=["MINUTO", "DIARIA", "MENSUAL"],
            state="readonly",
            width=20,
        )
        self.combo_modalidad.set("MINUTO")
        self.combo_modalidad.grid(row=1, column=1, sticky="ew", pady=4, padx=(6, 0))

        ttk.Label(ingreso_frame, text="Fecha ingreso (YYYY-MM-DD HH:MM):").grid(
            row=2, column=0, sticky="w", pady=4
        )
        self.entry_ingreso_fecha = ttk.Entry(ingreso_frame, width=22)
        self.entry_ingreso_fecha.insert(0, datetime.now().strftime("%Y-%m-%d %H:%M"))
        self.entry_ingreso_fecha.grid(row=2, column=1, sticky="ew", pady=4, padx=(6, 0))

        ttk.Button(
            ingreso_frame,
            text="Registrar Ingreso",
            command=self._registrar_ingreso,
        ).grid(row=3, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        ingreso_frame.columnconfigure(1, weight=1)

        # Salida y cobro
        salida_frame = ttk.LabelFrame(self, text="Registrar Salida y Cobro", padding=10)
        salida_frame.grid(row=0, column=1, sticky="nsew", padx=(6, 0), pady=(0, 8))

        ttk.Label(salida_frame, text="Patente:").grid(row=0, column=0, sticky="w", pady=4)
        self.entry_salida_patente = ttk.Entry(salida_frame, width=22)
        self.entry_salida_patente.grid(row=0, column=1, sticky="ew", pady=4, padx=(6, 0))

        ttk.Label(salida_frame, text="Fecha salida (YYYY-MM-DD HH:MM):").grid(
            row=1, column=0, sticky="w", pady=4
        )
        self.entry_salida_fecha = ttk.Entry(salida_frame, width=22)
        self.entry_salida_fecha.insert(0, datetime.now().strftime("%Y-%m-%d %H:%M"))
        self.entry_salida_fecha.grid(row=1, column=1, sticky="ew", pady=4, padx=(6, 0))

        self.label_resumen_cobro = ttk.Label(
            salida_frame,
            text="Seleccione o escriba una patente activa para cobrar.",
            foreground="#2b579a",
        )
        self.label_resumen_cobro.grid(row=2, column=0, columnspan=2, sticky="w", pady=(6, 4))

        ttk.Button(
            salida_frame,
            text="Calcular y Registrar Salida",
            command=self._registrar_salida,
        ).grid(row=3, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        salida_frame.columnconfigure(1, weight=1)

        # Tabla de estadías activas
        activas_frame = ttk.LabelFrame(self, text="Estadías Activas", padding=10)
        activas_frame.grid(row=1, column=0, columnspan=2, sticky="nsew")
        activas_frame.columnconfigure(0, weight=1)
        activas_frame.rowconfigure(0, weight=1)

        columnas = ("patente", "responsable", "modalidad", "ingreso")
        self.tree_activas = ttk.Treeview(
            activas_frame,
            columns=columnas,
            show="headings",
            height=10,
        )
        self.tree_activas.heading("patente", text="Patente")
        self.tree_activas.heading("responsable", text="Responsable")
        self.tree_activas.heading("modalidad", text="Modalidad")
        self.tree_activas.heading("ingreso", text="Fecha Ingreso")

        self.tree_activas.column("patente", width=130, anchor="center")
        self.tree_activas.column("responsable", width=230)
        self.tree_activas.column("modalidad", width=130, anchor="center")
        self.tree_activas.column("ingreso", width=190, anchor="center")

        self.tree_activas.bind("<<TreeviewSelect>>", self._al_seleccionar_activa)

        scrollbar = ttk.Scrollbar(activas_frame, orient="vertical", command=self.tree_activas.yview)
        self.tree_activas.configure(yscrollcommand=scrollbar.set)

        self.tree_activas.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

    def _parsear_fecha_opcional(self, texto: str) -> datetime | None:
        limpio = texto.strip()
        if not limpio:
            return None
        return datetime.strptime(limpio, "%Y-%m-%d %H:%M")

    def _al_seleccionar_activa(self, _event: tk.Event) -> None:
        seleccion = self.tree_activas.selection()
        if not seleccion:
            return
        valores = self.tree_activas.item(seleccion[0], "values")
        if valores:
            self.entry_salida_patente.delete(0, tk.END)
            self.entry_salida_patente.insert(0, valores[0])

    def _registrar_ingreso(self) -> None:
        try:
            fecha_ingreso = self._parsear_fecha_opcional(self.entry_ingreso_fecha.get())
            estadia = self.service.registrar_ingreso(
                patente=self.entry_ingreso_patente.get(),
                modalidad=self.combo_modalidad.get(),
                fecha_ingreso=fecha_ingreso,
            )
            messagebox.showinfo(
                "Ingreso registrado",
                f"Ingreso registrado para {estadia.vehiculo.patente}\n"
                f"Modalidad: {estadia.modalidad}\n"
                f"Fecha ingreso: {estadia.fecha_ingreso.strftime('%Y-%m-%d %H:%M')}",
            )
            self.entry_ingreso_patente.delete(0, tk.END)
            self.entry_ingreso_fecha.delete(0, tk.END)
            self.entry_ingreso_fecha.insert(0, datetime.now().strftime("%Y-%m-%d %H:%M"))
            self.on_data_changed()
        except (ValueError, RuntimeError) as exc:
            messagebox.showerror("Error al registrar ingreso", str(exc))

    def _registrar_salida(self) -> None:
        try:
            fecha_salida = self._parsear_fecha_opcional(self.entry_salida_fecha.get())
            estadia, _pago, importe = self.service.registrar_salida(
                patente=self.entry_salida_patente.get(),
                fecha_salida=fecha_salida,
            )
            importe_fmt = f"${importe:,}".replace(",", ".")
            mensaje = (
                f"Salida registrada para {estadia.vehiculo.patente}\n"
                f"Modalidad: {estadia.modalidad}\n"
                f"Ingreso: {estadia.fecha_ingreso.strftime('%Y-%m-%d %H:%M')}\n"
                f"Salida: {estadia.fecha_salida.strftime('%Y-%m-%d %H:%M')}\n"
                f"Total a pagar: {importe_fmt}"
            )
            self.label_resumen_cobro.configure(
                text=f"Último cobro ({estadia.vehiculo.patente}): {importe_fmt}"
            )
            messagebox.showinfo("Salida y cobro registrados", mensaje)
            self.entry_salida_patente.delete(0, tk.END)
            self.entry_salida_fecha.delete(0, tk.END)
            self.entry_salida_fecha.insert(0, datetime.now().strftime("%Y-%m-%d %H:%M"))
            self.on_data_changed()
        except (ValueError, RuntimeError) as exc:
            messagebox.showerror("Error al registrar salida", str(exc))

    def refrescar(self) -> None:
        for item in self.tree_activas.get_children():
            self.tree_activas.delete(item)

        for est in self.service.listar_estadias_activas():
            self.tree_activas.insert(
                "",
                tk.END,
                values=(
                    est.vehiculo.patente,
                    est.vehiculo.responsable,
                    est.modalidad,
                    est.fecha_ingreso.strftime("%Y-%m-%d %H:%M"),
                ),
            )