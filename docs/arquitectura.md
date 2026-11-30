# Arquitectura del Sistema de Gestión y Cobro de Estacionamiento

## 1. Modalidad y contexto del proyecto
- **Asignatura:** Programación 2
- **Integrante:** Joaquín Navarrete (`@joaquinnavarrete2026-png`)
- **Modalidad:** Trabajo individual (con historial de commits progresivos en la rama `main`).

## 2. Arquitectura por capas
El proyecto está organizado en capas desacopladas para separar reglas de negocio, persistencia, analítica e interfaz gráfica:

- **`domain/`**:
  - `modalidades.py`: clase abstracta `ModalidadCobro` (`ABC`) y subclases `CobroPorMinuto`, `CobroDiario` y `CobroMensual` con cálculo polimórfico sin estructuras condicionales en cadena.
  - `entidades.py`: entidades `Vehiculo`, `Estadia` y `Pago` con atributos privados (`__`), propiedades (`@property`) y validaciones de integridad.
- **`persistence/`**:
  - `database.py`: motor SQLAlchemy conectado a SQLite (`estacionamiento.db`), `SessionLocal`, `Base` e `init_db()`.
  - `models.py`: modelos ORM `VehiculoModel`, `EstadiaModel`, `SuscripcionModel` y `PagoModel` con claves primarias, foráneas y relaciones.
  - `repositories.py`: `EstacionamientoRepository` con consultas y transacciones atómicas (`commit` / `rollback`).
- **`services/`**:
  - `estacionamiento_service.py`: `EstacionamientoService` coordina registro de vehículos con patente única, suscripciones mensuales de 30 días, ingresos, salidas y cobros.
- **`analytics/`**:
  - `reportes.py`: funciones puras y de orden superior (`filter`, `map`, `functools.reduce`) para calcular recaudación por rango de fechas, desglose por modalidad, estado de estadías y filas de historial.
- **`ui/` y `main.py`**:
  - `main.py`: inicializa la base de datos, sesión, repositorio, servicio y ventana principal.
  - `ui/main_window.py` y `ui/tabs/`: interfaz en Tkinter dividida en pestañas (`vehiculos_tab.py`, `operaciones_tab.py` y `reportes_tab.py`).
- **`scripts/`**:
  - `seed_demo.py`: script idempotente para poblar datos de prueba y verificar flujos y reportes.

## 3. Reglas de cobro y consistencia transaccional
- **Por minuto (`MINUTO`):** tarifa por minuto con redondeo hacia arriba (`math.ceil`) y mínimo de 1 minuto.
- **Diaria (`DIARIA`):** tarifa por bloques de 24 horas desde el ingreso; mínimo 1 día y cualquier fracción adicional se cobra como día completo.
- **Mensual (`MENSUAL`):** suscripción de 30 días consecutivos; el cobro se registra al contratar y las estadías cubiertas por suscripción vigente no generan cobro adicional al egresar.
- **Atomicidad:** el cierre de estadía con su pago y la creación de suscripción mensual con su pago se ejecutan dentro de una misma transacción con `rollback()` ante fallos.