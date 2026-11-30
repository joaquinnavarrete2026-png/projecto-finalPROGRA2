from datetime import datetime, timedelta
from domain.entidades import Estadia, Pago, Vehiculo
from domain.modalidades import (
    CobroDiario,
    CobroMensual,
    CobroPorMinuto,
    ModalidadCobro,
)
from persistence.models import EstadiaModel, PagoModel, SuscripcionModel, VehiculoModel
from persistence.repositories import EstacionamientoRepository


class EstacionamientoService:
    """Coordina las reglas de negocio del estacionamiento usando el dominio y el repositorio."""

    def __init__(
        self,
        repository: EstacionamientoRepository,
        tarifa_minuto: int = 50,
        tarifa_diaria: int = 12000,
        tarifa_mensual: int = 85000,
    ) -> None:
        self.__repository = repository
        self.__modalidades: dict[str, ModalidadCobro] = {
            "MINUTO": CobroPorMinuto(tarifa_minuto),
            "DIARIA": CobroDiario(tarifa_diaria),
            "MENSUAL": CobroMensual(tarifa_mensual),
        }

    @property
    def repository(self) -> EstacionamientoRepository:
        return self.__repository

    @property
    def tarifa_minuto(self) -> int:
        return self.__modalidades["MINUTO"].tarifa

    @property
    def tarifa_diaria(self) -> int:
        return self.__modalidades["DIARIA"].tarifa

    @property
    def tarifa_mensual(self) -> int:
        return self.__modalidades["MENSUAL"].tarifa

    def obtener_modalidad(self, nombre: str) -> ModalidadCobro:
        clave = nombre.strip().upper()
        if clave not in self.__modalidades:
            raise ValueError(f"Modalidad desconocida: {nombre}")
        return self.__modalidades[clave]

    def registrar_vehiculo(self, patente: str, responsable: str, telefono: str) -> VehiculoModel:
        entidad = Vehiculo(patente=patente, responsable=responsable, telefono=telefono)
        existente = self.__repository.obtener_vehiculo_por_patente(entidad.patente)
        if existente is not None:
            raise ValueError(f"Ya existe un vehículo registrado con la patente {entidad.patente}.")
        return self.__repository.crear_vehiculo(
            patente=entidad.patente,
            responsable=entidad.responsable,
            telefono=entidad.telefono,
        )

    def listar_vehiculos(self) -> list[VehiculoModel]:
        return self.__repository.listar_vehiculos()

    def suscripcion_vigente_en_fecha(
        self,
        vehiculo_id: int,
        fecha_referencia: datetime,
    ) -> SuscripcionModel | None:
        suscripciones = self.__repository.listar_suscripciones_por_vehiculo(vehiculo_id)
        for sub in suscripciones:
            if sub.fecha_inicio <= fecha_referencia <= sub.fecha_fin:
                return sub
        return None

    def contratar_suscripcion_mensual(
        self,
        patente: str,
        fecha_inicio: datetime | None = None,
    ) -> tuple[SuscripcionModel, PagoModel]:
        patente_limpia = patente.strip().upper()
        if not patente_limpia:
            raise ValueError("Debe ingresar una patente válida.")

        vehiculo = self.__repository.obtener_vehiculo_por_patente(patente_limpia)
        if vehiculo is None:
            raise ValueError(f"No existe un vehículo registrado con la patente {patente_limpia}.")

        inicio = fecha_inicio or datetime.now()
        vigente = self.suscripcion_vigente_en_fecha(vehiculo.id, inicio)
        if vigente is not None:
            raise ValueError(
                f"El vehículo {vehiculo.patente} ya tiene una suscripción vigente hasta "
                f"{vigente.fecha_fin.strftime('%Y-%m-%d %H:%M')}."
            )

        modalidad_mensual = self.__modalidades["MENSUAL"]
        duracion = getattr(modalidad_mensual, "DURACION_DIAS", 30)
        fin = inicio + timedelta(days=duracion)
        monto = modalidad_mensual.tarifa

        return self.__repository.crear_suscripcion_y_registrar_pago(
            vehiculo_id=vehiculo.id,
            fecha_inicio=inicio,
            fecha_fin=fin,
            monto_pagado=monto,
            fecha_pago=inicio,
        )

    def registrar_ingreso(
        self,
        patente: str,
        modalidad: str,
        fecha_ingreso: datetime | None = None,
    ) -> EstadiaModel:
        ingreso = fecha_ingreso or datetime.now()
        patente_limpia = patente.strip().upper()
        vehiculo = self.__repository.obtener_vehiculo_por_patente(patente_limpia)
        if vehiculo is None:
            raise ValueError(
                f"La patente {patente_limpia} no está registrada. Regístrela primero en Vehículos."
            )

        estadia_activa = self.__repository.obtener_estadia_activa(vehiculo.id)
        if estadia_activa is not None:
            raise ValueError(
                f"El vehículo {vehiculo.patente} ya tiene una estadía activa desde "
                f"{estadia_activa.fecha_ingreso.strftime('%Y-%m-%d %H:%M')}."
            )

        entidad = Estadia(
            patente=vehiculo.patente,
            modalidad=modalidad,
            fecha_ingreso=ingreso,
        )

        if entidad.modalidad == "MENSUAL":
            vigente = self.suscripcion_vigente_en_fecha(vehiculo.id, ingreso)
            if vigente is None:
                raise ValueError(
                    f"El vehículo {vehiculo.patente} no cuenta con una suscripción mensual vigente "
                    f"para la fecha {ingreso.strftime('%Y-%m-%d %H:%M')}."
                )

        return self.__repository.registrar_ingreso(
            vehiculo_id=vehiculo.id,
            modalidad=entidad.modalidad,
            fecha_ingreso=entidad.fecha_ingreso,
        )

    def calcular_importe_estadia(
        self,
        estadia: EstadiaModel,
        fecha_salida: datetime,
    ) -> int:
        if estadia.modalidad == "MENSUAL":
            vigente = self.suscripcion_vigente_en_fecha(estadia.vehiculo_id, estadia.fecha_ingreso)
            if vigente is None:
                raise ValueError("La estadía mensual no tiene suscripción vigente asociada.")
            return 0

        estrategia = self.obtener_modalidad(estadia.modalidad)
        return estrategia.calcular_importe(estadia.fecha_ingreso, fecha_salida)

    def registrar_salida(
        self,
        patente: str,
        fecha_salida: datetime | None = None,
    ) -> tuple[EstadiaModel, PagoModel | None, int]:
        salida = fecha_salida or datetime.now()
        patente_limpia = patente.strip().upper()
        vehiculo = self.__repository.obtener_vehiculo_por_patente(patente_limpia)
        if vehiculo is None:
            raise ValueError(f"No existe un vehículo registrado con la patente {patente_limpia}.")

        estadia = self.__repository.obtener_estadia_activa(vehiculo.id)
        if estadia is None:
            raise ValueError(f"El vehículo {vehiculo.patente} no tiene una estadía activa.")

        # Valida coherencia de fechas en la entidad de dominio
        entidad_estadia = Estadia(
            patente=vehiculo.patente,
            modalidad=estadia.modalidad,
            fecha_ingreso=estadia.fecha_ingreso,
            fecha_salida=salida,
        )

        importe = self.calcular_importe_estadia(estadia, entidad_estadia.fecha_salida)
        if importe > 0:
            Pago(monto=importe, modalidad=estadia.modalidad, fecha_pago=salida)

        estadia_final, pago = self.__repository.finalizar_estadia_y_registrar_pago(
            estadia=estadia,
            fecha_salida=entidad_estadia.fecha_salida,
            monto=importe,
            fecha_pago=salida,
        )
        return estadia_final, pago, importe

    def listar_estadias_activas(self) -> list[EstadiaModel]:
        return self.__repository.listar_estadias_activas()

    def listar_todas_estadias(self) -> list[EstadiaModel]:
        return self.__repository.listar_todas_estadias()

    def listar_suscripciones(self) -> list[SuscripcionModel]:
        return self.__repository.listar_todas_suscripciones()

    def listar_pagos(self) -> list[PagoModel]:
        return self.__repository.listar_pagos()