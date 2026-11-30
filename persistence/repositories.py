from datetime import datetime
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, joinedload
from persistence.models import EstadiaModel, PagoModel, SuscripcionModel, VehiculoModel


class EstacionamientoRepository:
    """Operaciones de persistencia y transacciones atómicas con SQLAlchemy."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def crear_vehiculo(self, patente: str, responsable: str, telefono: str) -> VehiculoModel:
        try:
            vehiculo = VehiculoModel(
                patente=patente,
                responsable=responsable,
                telefono=telefono,
            )
            self.session.add(vehiculo)
            self.session.commit()
            self.session.refresh(vehiculo)
            return vehiculo
        except SQLAlchemyError as exc:
            self.session.rollback()
            raise RuntimeError(f"Error al registrar vehículo en la base de datos: {exc}") from exc

    def obtener_vehiculo_por_patente(self, patente: str) -> VehiculoModel | None:
        stmt = select(VehiculoModel).where(VehiculoModel.patente == patente.strip().upper())
        return self.session.execute(stmt).scalar_one_or_none()

    def listar_vehiculos(self) -> list[VehiculoModel]:
        stmt = select(VehiculoModel).order_by(VehiculoModel.patente.asc())
        return list(self.session.execute(stmt).scalars().all())

    def obtener_estadia_activa(self, vehiculo_id: int) -> EstadiaModel | None:
        stmt = (
            select(EstadiaModel)
            .where(
                EstadiaModel.vehiculo_id == vehiculo_id,
                EstadiaModel.estado == "ACTIVA",
            )
            .order_by(EstadiaModel.fecha_ingreso.desc())
        )
        return self.session.execute(stmt).scalars().first()

    def listar_estadias_activas(self) -> list[EstadiaModel]:
        stmt = (
            select(EstadiaModel)
            .options(joinedload(EstadiaModel.vehiculo))
            .where(EstadiaModel.estado == "ACTIVA")
            .order_by(EstadiaModel.fecha_ingreso.asc())
        )
        return list(self.session.execute(stmt).scalars().all())

    def listar_todas_estadias(self) -> list[EstadiaModel]:
        stmt = (
            select(EstadiaModel)
            .options(joinedload(EstadiaModel.vehiculo), joinedload(EstadiaModel.pagos))
            .order_by(EstadiaModel.fecha_ingreso.desc())
        )
        return list(self.session.execute(stmt).scalars().all())

    def registrar_ingreso(
        self,
        vehiculo_id: int,
        modalidad: str,
        fecha_ingreso: datetime,
    ) -> EstadiaModel:
        try:
            estadia = EstadiaModel(
                vehiculo_id=vehiculo_id,
                modalidad=modalidad,
                fecha_ingreso=fecha_ingreso,
                fecha_salida=None,
                estado="ACTIVA",
            )
            self.session.add(estadia)
            self.session.commit()
            self.session.refresh(estadia)
            return estadia
        except SQLAlchemyError as exc:
            self.session.rollback()
            raise RuntimeError(f"Error al registrar ingreso: {exc}") from exc

    def finalizar_estadia_y_registrar_pago(
        self,
        estadia: EstadiaModel,
        fecha_salida: datetime,
        monto: int,
        fecha_pago: datetime,
    ) -> tuple[EstadiaModel, PagoModel | None]:
        """Confirma salida y pago (si monto > 0) en una única transacción atómica."""
        try:
            estadia.fecha_salida = fecha_salida
            estadia.estado = "FINALIZADA"

            pago: PagoModel | None = None
            if monto > 0:
                pago = PagoModel(
                    estadia_id=estadia.id,
                    suscripcion_id=None,
                    modalidad=estadia.modalidad,
                    monto=monto,
                    fecha_pago=fecha_pago,
                )
                self.session.add(pago)

            self.session.commit()
            self.session.refresh(estadia)
            if pago is not None:
                self.session.refresh(pago)
            return estadia, pago
        except SQLAlchemyError as exc:
            self.session.rollback()
            raise RuntimeError(f"Error al registrar salida y cobro: {exc}") from exc

    def listar_suscripciones_por_vehiculo(self, vehiculo_id: int) -> list[SuscripcionModel]:
        stmt = (
            select(SuscripcionModel)
            .where(SuscripcionModel.vehiculo_id == vehiculo_id)
            .order_by(SuscripcionModel.fecha_inicio.asc())
        )
        return list(self.session.execute(stmt).scalars().all())

    def listar_todas_suscripciones(self) -> list[SuscripcionModel]:
        stmt = (
            select(SuscripcionModel)
            .options(joinedload(SuscripcionModel.vehiculo))
            .order_by(SuscripcionModel.fecha_inicio.desc())
        )
        return list(self.session.execute(stmt).scalars().all())

    def crear_suscripcion_y_registrar_pago(
        self,
        vehiculo_id: int,
        fecha_inicio: datetime,
        fecha_fin: datetime,
        monto_pagado: int,
        fecha_pago: datetime,
    ) -> tuple[SuscripcionModel, PagoModel]:
        """Crea suscripción mensual y registra su pago en una única transacción."""
        try:
            suscripcion = SuscripcionModel(
                vehiculo_id=vehiculo_id,
                fecha_inicio=fecha_inicio,
                fecha_fin=fecha_fin,
                monto_pagado=monto_pagado,
            )
            self.session.add(suscripcion)
            self.session.flush()

            pago = PagoModel(
                estadia_id=None,
                suscripcion_id=suscripcion.id,
                modalidad="MENSUAL",
                monto=monto_pagado,
                fecha_pago=fecha_pago,
            )
            self.session.add(pago)

            self.session.commit()
            self.session.refresh(suscripcion)
            self.session.refresh(pago)
            return suscripcion, pago
        except SQLAlchemyError as exc:
            self.session.rollback()
            raise RuntimeError(f"Error al contratar suscripción mensual: {exc}") from exc

    def listar_pagos(self) -> list[PagoModel]:
        stmt = (
            select(PagoModel)
            .options(
                joinedload(PagoModel.estadia).joinedload(EstadiaModel.vehiculo),
                joinedload(PagoModel.suscripcion).joinedload(SuscripcionModel.vehiculo),
            )
            .order_by(PagoModel.fecha_pago.desc())
        )
        return list(self.session.execute(stmt).scalars().all())