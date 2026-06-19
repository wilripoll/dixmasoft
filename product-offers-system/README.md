# Sistema de Solicitudes de Producto y Ofertas de Proveedores

Prueba técnica para el perfil **Líder de Desarrollo Bilingüe**.

Esta solución implementa una API REST con **Python + FastAPI** para gestionar solicitudes de productos, ofertas de proveedores y decisiones del cliente: aceptar, rechazar o contra ofertar.

## Stack técnico

- Python 3.11+
- FastAPI
- SQLAlchemy
- SQLite para ambiente local
- JWT para autenticación
- Roles de usuario: `CLIENT`, `SUPPLIER`, `ADMIN`
- Docker opcional

## Módulo implementado

Se implementó el componente:

**Gestión de solicitudes de productos y ofertas + proceso de aceptación, rechazo y contraoferta.**

El sistema permite:

- Registrar usuarios cliente o proveedor.
- Iniciar sesión y obtener token JWT.
- Crear solicitudes de producto como cliente.
- Ver solicitudes disponibles.
- Crear ofertas como proveedor.
- Aceptar una oferta como cliente.
- Rechazar una oferta como cliente.
- Crear una contraoferta como cliente.

## Estructura del proyecto

```text
product-offers-system/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── security.py
│   ├── dependencies.py
│   ├── routers/
│   │   ├── auth.py
│   │   ├── product_requests.py
│   │   └── offers.py
│   └── services/
│       ├── product_request_service.py
│       └── offer_service.py
├── Arquitectura/
│   ├── arquitectura.md
│   ├── Justificacion.md
│   └── gestion_de_equipo.md
├── tests/
├── requirements.txt
├── Dockerfile
├── .env.example
└── README.md
```

## Cómo ejecutar localmente

### 1. Crear entorno virtual

```bash
python -m venv .venv
```

### 2. Activar entorno virtual

Windows:

```bash
.venv\Scripts\activate
```

Linux / macOS:

```bash
source .venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Ejecutar aplicación

```bash
uvicorn app.main:app --reload
```

La API queda disponible en:

```text
http://127.0.0.1:8000
```

La documentación Swagger queda disponible en:

```text
http://127.0.0.1:8000/docs
```

## Cómo ejecutar con Docker

```bash
docker build -t product-offers-system .
docker run -p 8000:8000 product-offers-system
```

## Flujo de prueba rápido

### 1. Registrar cliente

```bash
curl -X POST http://127.0.0.1:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Cliente Demo",
    "email": "client@example.com",
    "password": "secret123",
    "role": "CLIENT"
  }'
```

### 2. Registrar proveedor

```bash
curl -X POST http://127.0.0.1:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Proveedor Demo",
    "email": "supplier@example.com",
    "password": "secret123",
    "role": "SUPPLIER"
  }'
```

### 3. Iniciar sesión como cliente

```bash
curl -X POST http://127.0.0.1:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "client@example.com", "password": "secret123"}'
```

Copiar el `access_token` de la respuesta.

### 4. Crear solicitud de producto

```bash
curl -X POST http://127.0.0.1:8000/product-requests \
  -H "Authorization: Bearer CLIENT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "product_name": "Computadores portátiles",
    "description": "Equipos para área administrativa",
    "quantity": 10,
    "max_budget": 25000,
    "desired_delivery_date": "2026-07-15"
  }'
```

### 5. Iniciar sesión como proveedor

```bash
curl -X POST http://127.0.0.1:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "supplier@example.com", "password": "secret123"}'
```

### 6. Crear oferta como proveedor

```bash
curl -X POST http://127.0.0.1:8000/product-requests/1/offers \
  -H "Authorization: Bearer SUPPLIER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "price": 23000,
    "delivery_days": 12,
    "message": "Oferta válida por 15 días"
  }'
```

### 7. Contra ofertar como cliente

```bash
curl -X POST http://127.0.0.1:8000/offers/1/counter-offer \
  -H "Authorization: Bearer CLIENT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "counter_price": 21500,
    "message": "Podemos cerrar en este valor si la entrega es en menos de 10 días"
  }'
```

### 8. Aceptar oferta como cliente

```bash
curl -X POST http://127.0.0.1:8000/offers/1/accept \
  -H "Authorization: Bearer CLIENT_TOKEN"
```

## Endpoints principales

| Método | Endpoint | Descripción |
|---|---|---|
| POST | `/auth/register` | Registro de usuarios |
| POST | `/auth/login` | Login y generación de JWT |
| POST | `/product-requests` | Crear solicitud como cliente |
| GET | `/product-requests` | Listar solicitudes |
| GET | `/product-requests/{id}` | Consultar solicitud |
| POST | `/product-requests/{id}/offers` | Crear oferta como proveedor |
| GET | `/product-requests/{id}/offers` | Listar ofertas de una solicitud |
| POST | `/offers/{id}/accept` | Aceptar oferta |
| POST | `/offers/{id}/reject` | Rechazar oferta |
| POST | `/offers/{id}/counter-offer` | Crear contraoferta |

## Seguridad

- Autenticación mediante JWT.
- Contraseñas almacenadas con hash usando bcrypt.
- Validación de roles para separar acciones de clientes y proveedores.
- Validación de propiedad: un cliente solo puede decidir sobre ofertas asociadas a sus propias solicitudes.

## Consideraciones de escalabilidad

Para producción, se recomienda:

- Migrar de SQLite a PostgreSQL.
- Agregar Redis para cache y procesamiento asíncrono.
- Implementar colas con Celery, RQ, RabbitMQ o SQS.
- Separar módulos por dominio si el sistema crece.
- Agregar observabilidad con logs estructurados, métricas y trazabilidad distribuida.
- Usar CI/CD con ejecución automática de pruebas, linting y despliegue.
