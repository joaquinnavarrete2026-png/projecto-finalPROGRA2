from persistence.database import SessionLocal, init_db
from persistence.repositories import EstacionamientoRepository
from services.estacionamiento_service import EstacionamientoService
from ui.main_window import MainWindow


def main() -> None:
    init_db()
    session = SessionLocal()
    try:
        repository = EstacionamientoRepository(session)
        service = EstacionamientoService(
            repository=repository,
            tarifa_minuto=50,
            tarifa_diaria=12000,
            tarifa_mensual=85000,
        )
        app = MainWindow(service=service)
        app.mainloop()
    finally:
        session.close()


if __name__ == "__main__":
    main()