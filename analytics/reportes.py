from collections.abc import Callable, Iterable
from datetime import date, datetime
from functools import reduce
from persistence.models import EstadiaModel, PagoModel, SuscripcionModel


def filtrar_registros(
    registros: Iterable,
    predicado: Callable,
) -> list:
    """Aplica un predicado puro usando filter() y devuelve una lista."""
    return list(filter(predicado, registros))


def transformar_registros(
    registros: Iterable,
    transformador: Callable,
) -> list:
    """Transforma elementos usando map() y devuelve una lista."""
    return list(map(transformador, registros))


def sumar_montos_pagos(pagos: Iterable[PagoModel]) -> int:
    """Suma el monto total de una colección de pagos usando functools.reduce."""
    montos = transformar_registros(pagos, lambda p: int(p.monto))
    return reduce(lambda acc, monto: acc + monto, montos, 0)


def filtrar_pagos_por_rango_fechas(
    pagos: Iterable[PagoModel],
    fecha_inicio: date,
    fecha_fin: date,
) -> list[PagoModel]:
    """Filtra pagos cuya fecha_pago (como fecha calendario) esté entre fecha_inicio y fecha_fin."""
    if fecha_fin < fecha_inicio:
        raise ValueError("La fecha final no puede ser anterior a la fecha inicial.")

    return filtrar_registros(
        pagos,
        lambda p: fecha_inicio <= p.fecha_pago.date() <= fecha_fin,
    )


def filtrar_pagos_por_modalidad(
    pagos: Iterable[PagoModel],
    modalidad: str,
) -> list[PagoModel]:
    """Filtra pagos según modalidad ('MINUTO', 'DIARIA', 'MENSUAL')."""
    modalidad_normalizada = modalidad.strip().upper()
    return filtrar_registros(
        pagos,
        lambda p: p.modalidad.strip().upper() == modalidad_normalizada,
    )


def total_recaudado_rango(
    pagos: Iterable[PagoModel],
    fecha_inicio: date,
    fecha_fin: date,
) -> int:
    """Calcula el total recaudado en un rango de fechas combinando filtro y reduce."""
    pagos_filtrados = filtrar_pagos_por_rango_fechas(pagos, fecha_inicio, fecha_fin)
    return sumar_montos_pagos(pagos_filtrados)


def desglose_recaudacion_por_modalidad(
    pagos: Iterable[PagoModel],
) -> dict[str, dict[str, int]]:
    """Devuelve cantidad de pagos y monto total por modalidad usando funciones puras."""
    modalidades = ("MINUTO", "DIARIA", "MENSUAL")
    resultado: dict[str, dict[str, int]] = {}

    for mod in modalidades:
        pagos_mod = filtrar_pagos_por_modalidad(pagos, mod)
        resultado[mod] = {
            "cantidad": len(pagos_mod),
            "total": sumar_montos_pagos(pagos_mod),
        }

    return resultado


def filtrar_suscripciones_vigentes(
    suscripciones: Iterable[SuscripcionModel],
    fecha_referencia: datetime | None = None,
) -> list[SuscripcionModel]:
    """Filtra suscripciones vigentes en fecha_referencia (por defecto, ahora)."""
    referencia = fecha_referencia or datetime.now()
    return filtrar_registros(
        suscripciones,
        lambda s: s.fecha_inicio <= referencia <= s.fecha_fin,
    )


def resumen_estadias_por_estado(
    estadias: Iterable[EstadiaModel],
) -> dict[str, int]:
    """Cuenta estadías activas y finalizadas usando filter()."""
    activas = filtrar_registros(estadias, lambda e: e.estado.strip().upper() == "ACTIVA")
    finalizadas = filtrar_registros(estadias, lambda e: e.estado.strip().upper() == "FINALIZADA")
    return {
        "activas": len(activas),
        "finalizadas": len(finalizadas),
        "total": len(activas) + len(finalizadas),
    }


def construir_filas_historial_pagos(pagos: Iterable[PagoModel]) -> list[dict[str, str]]:
    """Construye filas listas para mostrar en tablas o exportar usando map()."""
    return transformar_registros(
        pagos,
        lambda p: {
            "fecha": p.fecha_pago.strftime("%Y-%m-%d %H:%M"),
            "patente": (
                p.estadia.vehiculo.patente
                if p.estadia and p.estadia.vehiculo
                else (
                    p.suscripcion.vehiculo.patente
                    if p.suscripcion and p.suscripcion.vehiculo
                    else "N/A"
                )
            ),
            "modalidad": p.modalidad,
            "monto": f"${p.monto:,}".replace(",", "."),
            "concepto": "Suscripción 30 días" if p.suscripcion_id else "Estadía",
        },
    )