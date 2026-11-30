import tkinter as tk
from tkinter import ttk
from services.estacionamiento_service import EstacionamientoService
from ui.tabs.operaciones_tab import OperacionesTab
from ui.tabs.reportes_tab import ReportesTab
from ui.tabs.vehiculos_tab import VehiculosTab


class MainWindow(tk.Tk):
    """Ventana principal del sistema de gestión y cobro de estacionamiento."""

    def __init__(self, service: EstacionamientoService) -> None:
        super().__init__()
        self.service = service
        self.title("Sistema de Gestión y Cobro de Estacionamiento")
        self.geometry("860x580")
        self.minsize(780, 520)

        self._construir_ui()

    def _construir_ui(self) -> None:
        notebook = ttk.Notebook(self)
        notebook.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        self.vehiculos_tab = VehiculosTab(
            notebook,
            service=self.service,
            on_data_changed=self._refrescar_todo,
        )
        self.operaciones_tab = OperacionesTab(
            notebook,
            service=self.service,
            on_data_changed=self._refrescar_todo,
        )
        self.reportes_tab = ReportesTab(
            notebook,
            service=self.service,
        )

        notebook.add(self.vehiculos_tab, text="Vehículos y Mensuales")
        notebook.add(self.operaciones_tab, text="Ingresos y Salidas")
        notebook.add(self.reportes_tab, text="Historial y Reportes")

    def _refrescar_todo(self) -> None:
        self.vehiculos_tab.refrescar()
        self.operaciones_tab.refrescar()
        self.reportes_tab.refrescar()