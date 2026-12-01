# Diagrama de Clases UML

```mermaid
classDiagram
    class ModalidadCobro {
        <<abstract>>
        -int __tarifa
        +tarifa int
        +calcular_importe(fecha_ingreso, fecha_salida)* int
    }

    class CobroPorMinuto {
        +calcular_importe(fecha_ingreso, fecha_salida) int
    }

    class CobroDiario {
        +calcular_importe(fecha_ingreso, fecha_salida) int
    }

    class CobroMensual {
        +int DURACION_DIAS
        +calcular_importe(fecha_ingreso, fecha_salida) int
    }

    class Vehiculo {
        -str __patente
        -str __responsable
        -str __telefono
        +patente str
        +responsable str
        +telefono str
    }

    class Estadia {
        -str __patente
        -str __modalidad
        -datetime __fecha_ingreso
        -datetime __fecha_salida
        +patente str
        +modalidad str
        +fecha_ingreso datetime
        +fecha_salida datetime
    }

    class Pago {
        -int __monto
        -str __modalidad
        -datetime __fecha_pago
        +monto int
        +modalidad str
        +fecha_pago datetime
    }

    class EstacionamientoRepository {
        -Session __session
        +crear_vehiculo(...) VehiculoModel
        +registrar_ingreso(...) EstadiaModel
        +finalizar_estadia_y_registrar_pago(...) tuple
        +crear_suscripcion_y_registrar_pago(...) tuple
    }

    class EstacionamientoService {
        -EstacionamientoRepository __repository
        -dict __modalidades
        +registrar_vehiculo(...) VehiculoModel
        +contratar_suscripcion_mensual(...) tuple
        +registrar_ingreso(...) EstadiaModel
        +registrar_salida(...) tuple
    }

    ModalidadCobro <|-- CobroPorMinuto
    ModalidadCobro <|-- CobroDiario
    ModalidadCobro <|-- CobroMensual
    EstacionamientoService --> EstacionamientoRepository
    EstacionamientoService --> ModalidadCobro
    EstacionamientoService ..> Vehiculo
    EstacionamientoService ..> Estadia
    EstacionamientoService ..> Pago
```