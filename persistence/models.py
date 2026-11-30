from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from persistence.database import Base


class VehiculoModel(Base):
    """Tabla de vehículos registrados en el estacionamiento."""

    __tablename__ = "vehiculos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    patente: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    responsable: Mapped[str] = mapped_column(String(120), nullable=False)
    telefono: Mapped[str] = mapped_column(String(40), nullable=False)

    estadias: Mapped[list["EstadiaModel"]] = relationship(
        back_populates="vehiculo",
        cascade="all, delete-orphan",
    )
    suscripciones: Mapped[list["SuscripcionModel"]] = relationship(
        back_populates="vehiculo",
        cascade="all, delete-orphan",
    )


class EstadiaModel(Base):
    """Tabla de ingresos y salidas de vehículos."""

    __tablename__ = "estadias"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    vehiculo_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("vehiculos.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    modalidad: Mapped[str] = mapped_column(String(20), nullable=False)
    fecha_ingreso: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    fecha_salida: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    estado: Mapped[str] = mapped_column(String(20), nullable=False, default="ACTIVA", index=True)

    vehiculo: Mapped["VehiculoModel"] = relationship(back_populates="estadias")
    pagos: Mapped[list["PagoModel"]] = relationship(back_populates="estadia")


class SuscripcionModel(Base):
    """Tabla de suscripciones mensuales de 30 días consecutivos."""

    __tablename__ = "suscripciones"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    vehiculo_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("vehiculos.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    fecha_inicio: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    fecha_fin: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    monto_pagado: Mapped[int] = mapped_column(Integer, nullable=False)

    vehiculo: Mapped["VehiculoModel"] = relationship(back_populates="suscripciones")
    pagos: Mapped[list["PagoModel"]] = relationship(back_populates="suscripcion")


class PagoModel(Base):
    """Tabla de pagos generados por estadías o suscripciones mensuales."""

    __tablename__ = "pagos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    estadia_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("estadias.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    suscripcion_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("suscripciones.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    modalidad: Mapped[str] = mapped_column(String(20), nullable=False)
    monto: Mapped[int] = mapped_column(Integer, nullable=False)
    fecha_pago: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    estadia: Mapped["EstadiaModel | None"] = relationship(back_populates="pagos")
    suscripcion: Mapped["SuscripcionModel | None"] = relationship(back_populates="pagos")