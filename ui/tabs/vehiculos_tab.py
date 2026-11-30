from datetime import datetime
import tkinter as tk
from tkinter import messagebox, ttk
from services.estacionamiento_service import EstacionamientoService


class VehiculosTab(ttk.Frame):
    """Pestaña para registrar vehículos y contratar suscripciones mensuales de 30 días."""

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

        # Panel izquierdo: registro de vehículo
        form_vehiculo = ttk.LabelFrame(self, text="Registrar Vehículo", padding=10)
        form_vehiculo.grid(row=0, column=0, sticky="nsew", padx=(0, 6), pady=(0, 8))

        ttk.Label(form_vehiculo, text="Patente:").grid(row=0, column=0, sticky="w", pady=4)
        self.entry_patente = ttk.Entry(form_vehiculo, width=24)
        self.entry_patente.grid(row=0, column=1, sticky="ew", pady=4, padx=(6, 0))

        ttk.Label(form_vehiculo, text="Responsable:").grid(row=1, column=0, sticky="w", pady=4)
        self.entry_responsable = ttk.Entry(form_vehiculo, width=24)
        self.entry_responsable.grid(row=1, column=1, sticky="ew", pady=4, padx=(6, 0))

        ttk.Label(form_vehiculo, text="Teléfono:").grid(row=2, column=0, sticky="w", pady=4)
        self.entry_telefono = ttk.Entry(form_vehiculo, width=24)
        self.entry_telefono.grid(row=2, column=1, sticky="ew", pady=4, padx=(6, 0))

        ttk.Button(
            form_vehiculo,
            text="Registrar Vehículo",
            command=self._registrar_vehiculo,
        ).grid(row=3, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        form_vehiculo.columnconfigure(1, weight=1)

        # Panel derecho: suscripción mensual de 30 días
        form_mensual = ttk.LabelFrame(
            self,
            text=f"Suscripción Mensual (30 días - ${self.service.tarifa_mensual:,})".replace(",", "."),
            padding=10,
        )
        form_mensual.grid(row=0, column=1, sticky="nsew", padx=(6, 0), pady=(0, 8))

        ttk.Label(form_mensual, text="Patente:").grid(row=0, column=0, sticky="w", pady=4)
        self.entry_sub_patente = ttk.Entry(form_mensual, width=24)
        self.entry_sub_patente.grid(row=0, column=1, sticky="ew", pady=4, padx=(6, 0))

        ttk.Label(form_mensual, text="Fecha inicio (YYYY-MM-DD HH:MM):").grid(
            row=1, column=0, sticky="w", pady=4
        )
        self.entry_sub_fecha = ttk.Entry(form_mensual, width=24)
        self.entry_sub_fecha.insert(0, datetime.now().strftime("%Y-%m-%d %H:%M"))
        self.entry_sub_fecha.grid(row=1, column=1, sticky="ew", pady=4, padx=(6, 0))

        ttk.Button(
            form_mensual,
            text="Contratar Suscripción (30 días)",
            command=self._contratar_suscripcion,
        ).grid(row=2, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        form_mensual.columnconfigure(1, weight=1)

        # Tabla inferior: vehículos registrados
        tabla_frame = ttk.LabelFrame(self, text="Vehículos Registrados", padding=10)
        tabla_frame.grid(row=1, column=0, columnspan=2, sticky="nsew")
        tabla_frame.columnconfigure(0, weight=1)
        tabla_frame.rowconfigure(0, weight=1)

        columnas = ("patente", "responsable", "telefono", "suscripcion")
        self.tree_vehiculos = ttk.Treeview(
            tabla_frame,
            columns=columnas,
            show="headings",
            height=10,
        )
        self.tree_vehiculos.heading("patente", text="Patente")
        self.tree_vehiculos.heading("responsable", text="Responsable")
        self.tree_vehiculos.heading("telefono", text="Teléfono")
        self.tree_vehiculos.heading("suscripcion", text="Suscripción Vigente")

        self.tree_vehiculos.column("patente", width=120, anchor="center")
        self.tree_vehiculos.column("responsable", width=220)
        self.tree_vehiculos.column("telefono", width=150, anchor="center")
        self.tree_vehiculos.column("suscripcion", width=260, anchor="center")

        scrollbar = ttk.Scrollbar(tabla_frame, orient="vertical", command=self.tree_vehiculos.yview)
        self.tree_vehiculos.configure(yscrollcommand=scrollbar.set)

        self.tree_vehiculos.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

    def _parsear_fecha_opcional(self, texto: str) -> datetime | None:
        limpio = texto.strip()
        if not limpio:
            return None
        return datetime.strptime(limpio, "%Y-%m-%d %H:%M")

    def _registrar_vehiculo(self) -> None:
        try:
            vehiculo = self.service.registrar_vehiculo(
                patente=self.entry_patente.get(),
                responsable=self.entry_responsable.get(),
                telefono=self.entry_telefono.get(),
            )
            messagebox.showinfo(
                "Vehículo registrado",
                f"Vehículo {vehiculo.patente} registrado correctamente.",
            )
            self.entry_patente.delete(0, tk.END)
            self.entry_responsable.delete(0, tk.END)
            self.entry_telefono.delete(0, tk.END)
            self.on_data_changed()
        except (ValueError, RuntimeError) as exc:
            messagebox.showerror("Error al registrar vehículo", str(exc))

    def _contratar_suscripcion(self) -> None:
        try:
            fecha_inicio = self._parsear_fecha_opcional(self.entry_sub_fecha.get())
            sub, pago = self.service.contratar_suscripcion_mensual(
                patente=self.entry_sub_patente.get(),
                fecha_inicio=fecha_inicio,
            )
            monto_fmt = f"${pago.monto:,}".replace(",", ".")
            messagebox.showinfo(
                "Suscripción activada",
                f"Suscripción de 30 días registrada.\n"
                f"Vigente hasta: {sub.fecha_fin.strftime('%Y-%m-%d %H:%M')}\n"
                f"Monto cobrado: {monto_fmt}",
            )
            self.entry_sub_patente.delete(0, tk.END)
            self.on_data_changed()
        except (ValueError, RuntimeError) as exc:
            messagebox.showerror("Error en suscripción", str(exc))

    def refrescar(self) -> None:
        for item in self.tree_vehiculos.get_children():
            self.tree_vehiculos.delete(item)

        ahora = datetime.now()
        for v in self.service.listar_vehiculos():
            vigente = self.service.suscripcion_vigente_en_fecha(v.id, ahora)
            estado_sub = (
                f"Vigente hasta {vigente.fecha_fin.strftime('%Y-%m-%d %H:%M')}"
                if vigente is not None
                else "Sin suscripción vigente"
            )
            self.tree_vehiculos.insert(
                "",
                tk.END,
                values=(v.patente, v.responsable, v.telefono, estado_sub),
            )