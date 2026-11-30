from datetime import datetime, timedelta
from persistence.database import SessionLocal, init_db
from persistence.repositories import EstacionamientoRepository
from services.estacionamiento_service import EstacionamientoService


def poblar_datos_demo() -> None:
    """Inserta datos de ejemplo idempotentes para probar flujos y reportes."""
    init_db()
    session = SessionLocal()
    try:
        repo = EstacionamientoRepository(session)
        service = EstacionamientoService(repository=repo)

        vehiculos_demo = [
            ("ABCD12", "Camila Rojas", "+56 9 8111 2233"),
            ("EFGH34", "Matías Soto", "+56 9 8222 3344"),
            ("IJKL56", "Valentina Muñoz", "+56 9 8333 4455"),
            ("MNOP78", "Diego Fuentes", "+56 9 8444 5566"),
        ]

        for patente, responsable, telefono in vehiculos_demo:
            if repo.obtener_vehiculo_por_patente(patente) is None:
                service.registrar_vehiculo(patente, responsable, telefono)

        ahora = datetime.now()

        # 1. Suscripción mensual vigente para ABCD12
        vehiculo_mensual = repo.obtener_vehiculo_por_patente("ABCD12")
        if vehiculo_mensual and service.suscripcion_vigente_en_fecha(vehiculo_mensual.id, ahora) is None:
            service.contratar_suscripcion_mensual("ABCD12", fecha_inicio=ahora - timedelta(days=5))

        # 2. Estadía finalizada por minuto (ej. 45 min) para EFGH34
        vehiculo_min = repo.obtener_vehiculo_por_patente("EFGH34")
        if vehiculo_min and repo.obtener_estadia_activa(vehiculo_min.id) is None and not vehiculo_min.estadias:
            ingreso_min = ahora - timedelta(hours=2, minutes=45)
            salida_min = ahora - timedelta(hours=2)
            service.registrar_ingreso("EFGH34", "MINUTO", fecha_ingreso=ingreso_min)
            service.registrar_salida("EFGH34", fecha_salida=salida_min)

        # 3. Estadía finalizada diaria (ej. 26 horas -> 2 días) para IJKL56
        vehiculo_dia = repo.obtener_vehiculo_por_patente("IJKL56")
        if vehiculo_dia and repo.obtener_estadia_activa(vehiculo_dia.id) is None and not vehiculo_dia.estadias:
            ingreso_dia = ahora - timedelta(days=2, hours=2)
            salida_dia = ahora - timedelta(days=1)
            service.registrar_ingreso("IJKL56", "DIARIA", fecha_ingreso=ingreso_dia)
            service.registrar_salida("IJKL56", fecha_salida=salida_dia)

        # 4. Estadía activa para MNOP78
        vehiculo_activa = repo.obtener_vehiculo_por_patente("MNOP78")
        if vehiculo_activa and repo.obtener_estadia_activa(vehiculo_activa.id) is None:
            service.registrar_ingreso("MNOP78", "MINUTO", fecha_ingreso=ahora - timedelta(minutes=25))

        print("Datos demo cargados correctamente.")
    finally:
        session.close()


if __name__ == "__main__":
    poblar_datos_demo()