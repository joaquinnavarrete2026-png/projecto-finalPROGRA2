from abc import ABC, abstractmethod
from datetime import datetime
import math


class ModalidadCobro(ABC):
    """Clase abstracta base para las modalidades de cobro del estacionamiento."""

    def __init__(self, nombre: str, tarifa: int) -> None:
        self.__nombre = ""
        self.__tarifa = 0
        self.nombre = nombre
        self.tarifa = tarifa

    @property
    def nombre(self) -> str:
        return self.__nombre

    @nombre.setter
    def nombre(self, valor: str) -> None:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError("El nombre de la modalidad no puede estar vacío.")
        self.__nombre = valor.strip().upper()

    @property
    def tarifa(self) -> int:
        return self.__tarifa

    @tarifa.setter
    def tarifa(self, valor: int) -> None:
        if isinstance(valor, bool) or not isinstance(valor, int) or valor <= 0:
            raise ValueError("La tarifa debe ser un número entero positivo mayor que 0.")
        self.__tarifa = valor

    @abstractmethod
    def calcular_importe(self, fecha_ingreso: datetime, fecha_salida: datetime) -> int:
        """Calcula el importe en pesos chilenos para una estadía entre dos fechas."""


class CobroPorMinuto(ModalidadCobro):
    """Cobra por minuto de permanencia, redondeando fracciones hacia arriba (mín. 1 min)."""

    def __init__(self, tarifa_por_minuto: int) -> None:
        super().__init__("MINUTO", tarifa_por_minuto)

    def calcular_importe(self, fecha_ingreso: datetime, fecha_salida: datetime) -> int:
        if fecha_salida < fecha_ingreso:
            raise ValueError("La fecha de salida no puede ser anterior a la fecha de ingreso.")
        segundos = (fecha_salida - fecha_ingreso).total_seconds()
        minutos = max(1, math.ceil(segundos / 60))
        return minutos * self.tarifa


class CobroDiario(ModalidadCobro):
    """Cobra por bloques de 24 horas desde el ingreso (mín. 1 día, fracción = 1 día)."""

    SEGUNDOS_POR_DIA = 86400

    def __init__(self, tarifa_diaria: int) -> None:
        super().__init__("DIARIA", tarifa_diaria)

    def calcular_importe(self, fecha_ingreso: datetime, fecha_salida: datetime) -> int:
        if fecha_salida < fecha_ingreso:
            raise ValueError("La fecha de salida no puede ser anterior a la fecha de ingreso.")
        segundos = (fecha_salida - fecha_ingreso).total_seconds()
        dias = max(1, math.ceil(segundos / self.SEGUNDOS_POR_DIA))
        return dias * self.tarifa


class CobroMensual(ModalidadCobro):
    """Modalidad mensual: el cobro de 30 días ocurre al contratar y las estadías
    cubiertas por suscripción vigente no generan cobro adicional al salir."""

    DURACION_DIAS = 30

    def __init__(self, tarifa_mensual: int) -> None:
        super().__init__("MENSUAL", tarifa_mensual)

    @property
    def valor_suscripcion(self) -> int:
        return self.tarifa

    def calcular_importe(self, fecha_ingreso: datetime, fecha_salida: datetime) -> int:
        if fecha_salida < fecha_ingreso:
            raise ValueError("La fecha de salida no puede ser anterior a la fecha de ingreso.")
        return 0