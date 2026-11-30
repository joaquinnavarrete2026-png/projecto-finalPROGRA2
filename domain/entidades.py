from datetime import datetime


class Vehiculo:
    """Entidad de dominio que representa un vehículo y su contacto responsable."""

    def __init__(self, patente: str, responsable: str, telefono: str) -> None:
        self.__patente = ""
        self.__responsable = ""
        self.__telefono = ""
        self.patente = patente
        self.responsable = responsable
        self.telefono = telefono

    @property
    def patente(self) -> str:
        return self.__patente

    @patente.setter
    def patente(self, valor: str) -> None:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError("La patente no puede estar vacía.")
        self.__patente = valor.strip().upper()

    @property
    def responsable(self) -> str:
        return self.__responsable

    @responsable.setter
    def responsable(self, valor: str) -> None:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError("El nombre del responsable no puede estar vacío.")
        self.__responsable = valor.strip()

    @property
    def telefono(self) -> str:
        return self.__telefono

    @telefono.setter
    def telefono(self, valor: str) -> None:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError("El teléfono de contacto no puede estar vacío.")
        self.__telefono = valor.strip()


class Estadia:
    """Entidad de dominio para una estadía de vehículo dentro del estacionamiento."""

    def __init__(
        self,
        patente: str,
        modalidad: str,
        fecha_ingreso: datetime,
        fecha_salida: datetime | None = None,
    ) -> None:
        self.__patente = ""
        self.__modalidad = ""
        self.__fecha_ingreso = fecha_ingreso
        self.__fecha_salida: datetime | None = None
        self.patente = patente
        self.modalidad = modalidad
        self.fecha_ingreso = fecha_ingreso
        if fecha_salida is not None:
            self.fecha_salida = fecha_salida

    @property
    def patente(self) -> str:
        return self.__patente

    @patente.setter
    def patente(self, valor: str) -> None:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError("La patente de la estadía no puede estar vacía.")
        self.__patente = valor.strip().upper()

    @property
    def modalidad(self) -> str:
        return self.__modalidad

    @modalidad.setter
    def modalidad(self, valor: str) -> None:
        normalizada = valor.strip().upper() if isinstance(valor, str) else ""
        if normalizada not in {"MINUTO", "DIARIA", "MENSUAL"}:
            raise ValueError("Modalidad inválida. Use MINUTO, DIARIA o MENSUAL.")
        self.__modalidad = normalizada

    @property
    def fecha_ingreso(self) -> datetime:
        return self.__fecha_ingreso

    @fecha_ingreso.setter
    def fecha_ingreso(self, valor: datetime) -> None:
        if not isinstance(valor, datetime):
            raise ValueError("La fecha de ingreso debe ser un objeto datetime válido.")
        if self.__fecha_salida is not None and valor > self.__fecha_salida:
            raise ValueError("La fecha de ingreso no puede ser posterior a la salida.")
        self.__fecha_ingreso = valor

    @property
    def fecha_salida(self) -> datetime | None:
        return self.__fecha_salida

    @fecha_salida.setter
    def fecha_salida(self, valor: datetime | None) -> None:
        if valor is None:
            self.__fecha_salida = None
            return
        if not isinstance(valor, datetime):
            raise ValueError("La fecha de salida debe ser un objeto datetime válido.")
        if valor < self.__fecha_ingreso:
            raise ValueError("La fecha de salida no puede ser anterior a la fecha de ingreso.")
        self.__fecha_salida = valor


class Pago:
    """Entidad de dominio para registrar un cobro realizado."""

    def __init__(self, monto: int, modalidad: str, fecha_pago: datetime) -> None:
        self.__monto = 0
        self.__modalidad = ""
        self.__fecha_pago = fecha_pago
        self.monto = monto
        self.modalidad = modalidad
        self.fecha_pago = fecha_pago

    @property
    def monto(self) -> int:
        return self.__monto

    @monto.setter
    def monto(self, valor: int) -> None:
        if isinstance(valor, bool) or not isinstance(valor, int) or valor < 0:
            raise ValueError("El monto del pago debe ser un entero mayor o igual a 0.")
        self.__monto = valor

    @property
    def modalidad(self) -> str:
        return self.__modalidad

    @modalidad.setter
    def modalidad(self, valor: str) -> None:
        normalizada = valor.strip().upper() if isinstance(valor, str) else ""
        if normalizada not in {"MINUTO", "DIARIA", "MENSUAL"}:
            raise ValueError("Modalidad de pago inválida.")
        self.__modalidad = normalizada

    @property
    def fecha_pago(self) -> datetime:
        return self.__fecha_pago

    @fecha_pago.setter
    def fecha_pago(self, valor: datetime) -> None:
        if not isinstance(valor, datetime):
            raise ValueError("La fecha de pago debe ser un objeto datetime válido.")
        self.__fecha_pago = valor