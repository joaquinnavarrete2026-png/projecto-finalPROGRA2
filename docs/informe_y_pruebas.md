# Informe del Proyecto y Evidencias de Pruebas

## 1. Aplicación de contenidos del curso
- **POO y diseño en capas:** separación en `domain/`, `persistence/`, `services/`, `analytics/` y `ui/`. Uso de `ABC` en `ModalidadCobro` con cálculo polimórfico en `CobroPorMinuto`, `CobroDiario` y `CobroMensual`, además de encapsulamiento con atributos privados (`__`) y propiedades (`@property`) en las entidades.
- **Persistencia y transacciones:** modelos ORM con SQLAlchemy sobre SQLite (`VehiculoModel`, `EstadiaModel`, `SuscripcionModel`, `PagoModel`) y operaciones atómicas con `commit()` y `rollback()` en `EstacionamientoRepository`.
- **Programación funcional:** uso de `filter`, `map` y `functools.reduce` en `analytics/reportes.py` para filtrar pagos por fecha o modalidad, sumar montos y construir filas de reportes.
- **Interfaz gráfica:** ventana principal en Tkinter con pestañas modulares (`Vehículos y Mensuales`, `Ingresos y Salidas`, `Historial y Reportes`).

## 2. Evidencias de pruebas realizadas
1. **Carga de datos de prueba (`scripts/seed_demo.py`):** ejecución idempotente creando vehículos, suscripción mensual vigente, estadías finalizadas y una estadía activa.
2. **Registro de vehículo y patente única:** alta exitosa de patentes nuevas y rechazo con mensaje de error ante patentes duplicadas.
3. **Cobro por minuto, diario y mensual:** verificación de redondeo hacia arriba por minuto, bloques de 24 horas en modalidad diaria y cobertura de suscripción de 30 días en modalidad mensual.
4. **Reportes y filtros:** comprobación del cálculo de recaudación por rango de fechas, desglose por modalidad y actualización del historial de pagos.

> Adjunta aquí o en `docs/evidencias/` las capturas de la interfaz funcionando y de los resultados de prueba.