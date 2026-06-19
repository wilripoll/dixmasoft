# Arquitectura del Sistema

## Objetivo

Diseñar una aplicación básica y mantenible para gestionar solicitudes de productos entre clientes y proveedores, permitiendo la creación de solicitudes, generación de ofertas y toma de decisiones por parte del cliente.

## Arquitectura propuesta

Se propone una arquitectura modular por capas:

```mermaid
flowchart TD
    A[Cliente / Proveedor] --> B[API REST - FastAPI]
    B --> C[Routers]
    C --> D[Service Layer]
    D --> E[SQLAlchemy ORM]
    E --> F[(Base de Datos)]
```

## Capas

### 1. API / Routers

Responsable de exponer endpoints REST, validar datos de entrada y delegar la lógica al servicio correspondiente.

Archivos principales:

- `app/routers/auth.py`
- `app/routers/product_requests.py`
- `app/routers/offers.py`

### 2. Service Layer

Contiene la lógica de negocio:

- Crear solicitudes de producto.
- Validar si una solicitud puede recibir ofertas.
- Aceptar ofertas.
- Rechazar ofertas.
- Crear contraofertas.
- Actualizar estados de solicitudes y ofertas.

Archivos principales:

- `app/services/product_request_service.py`
- `app/services/offer_service.py`

### 3. Persistencia

SQLAlchemy se usa para mapear entidades y administrar la persistencia.

Entidades principales:

- `User`
- `ProductRequest`
- `Offer`

### 4. Seguridad

La seguridad se maneja con:

- JWT para autenticación.
- Hash de contraseñas con bcrypt.
- Roles: `CLIENT`, `SUPPLIER`, `ADMIN`.
- Validaciones de autorización por rol y propiedad.

## Modelo de dominio

```mermaid
erDiagram
    USER ||--o{ PRODUCT_REQUEST : creates
    USER ||--o{ OFFER : submits
    PRODUCT_REQUEST ||--o{ OFFER : receives

    USER {
        int id
        string full_name
        string email
        string role
        string hashed_password
    }

    PRODUCT_REQUEST {
        int id
        int client_id
        string product_name
        int quantity
        decimal max_budget
        string status
    }

    OFFER {
        int id
        int product_request_id
        int supplier_id
        decimal price
        int delivery_days
        string status
        decimal client_counter_price
    }
```

## Flujo principal

```mermaid
sequenceDiagram
    participant C as Cliente
    participant API as API
    participant P as Proveedor
    participant DB as Base de Datos

    C->>API: Crear solicitud de producto
    API->>DB: Guardar solicitud OPEN
    P->>API: Consultar solicitudes abiertas
    P->>API: Crear oferta
    API->>DB: Guardar oferta PENDING
    C->>API: Revisar oferta
    C->>API: Aceptar / Rechazar / Contraofertar
    API->>DB: Actualizar estados
```

## Estados

### Solicitud de producto

- `OPEN`: solicitud creada y disponible para ofertas.
- `IN_NEGOTIATION`: existe al menos una oferta o contraoferta.
- `ACCEPTED`: el cliente aceptó una oferta.
- `REJECTED`: solicitud rechazada.
- `CLOSED`: solicitud cerrada.

### Oferta

- `PENDING`: oferta enviada por proveedor.
- `ACCEPTED`: oferta aceptada por cliente.
- `REJECTED`: oferta rechazada por cliente.
- `COUNTER_OFFERED`: cliente realizó contraoferta.

## Escalabilidad

La arquitectura permite evolucionar hacia:

- PostgreSQL como base de datos principal.
- Redis para cache y colas.
- Workers asíncronos para notificaciones y tareas pesadas.
- Microservicios si los dominios crecen.
- API Gateway si se requiere exposición externa controlada.
- Observabilidad con logs estructurados, métricas y trazas.
