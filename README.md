# Sistema de Gestión y Cobro de Estacionamiento

Proyecto final de **Programación 2** desarrollado en Python con POO, programación funcional, SQLAlchemy + SQLite y Tkinter.

## Integrante y modalidad
- **Nombre:** Joaquín Navarrete
- **Usuario de GitHub:** @joaquinnavarrete2026-png
- **Modalidad:** Trabajo individual

## Tarifas configuradas (CLP)
- **Por minuto:** $50 por minuto (mínimo 1 minuto, redondeo hacia arriba)
- **Diaria:** $12.000 por bloque de 24 horas (mínimo 1 día, fracción adicional se cobra como día completo)
- **Mensual:** $85.000 por suscripción de 30 días consecutivos

## Estructura del proyecto
- `domain/`: clases abstractas (`ABC`), modalidades de cobro y entidades encapsuladas (`@property`).
- `persistence/`: configuración de SQLite con SQLAlchemy, modelos ORM y repositorio transaccional (`commit` / `rollback`).
- `services/`: reglas de negocio, patentes únicas, suscripciones mensuales y cálculo polimórfico.
- `analytics/`: funciones puras y de orden superior (`filter`, `map`, `functools.reduce`) para reportes y métricas.
- `ui/` y `main.py`: interfaz gráfica en Tkinter dividida en pestañas y punto de entrada.
- `scripts/seed_demo.py`: script de datos de prueba para poblar escenarios y verificar reportes.
- `docs/arquitectura.md`: detalle de arquitectura en capas, clases y reglas del sistema.

## Instalación y ejecución
```bash
pip install -r requirements.txt
python scripts/seed_demo.py
python main.py
```

## Ejemplo de uso
1. Ejecuta `python scripts/seed_demo.py` para cargar vehículos de ejemplo, una suscripción mensual vigente, estadías finalizadas (por minuto y diaria) y una estadía activa.
2. Ejecuta `python main.py` para abrir la interfaz gráfica.
3. En **Vehículos y Mensuales**, registra un nuevo vehículo con patente única o contrata una suscripción de 30 días.
4. En **Ingresos y Salidas**, registra el ingreso de un vehículo en modalidad `MINUTO`, `DIARIA` o `MENSUAL`, y al egresar calcula y registra el pago correspondiente.
5. En **Historial y Reportes**, consulta la recaudación por rango de fechas, el desglose por modalidad y el historial de pagos.