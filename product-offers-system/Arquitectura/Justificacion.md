# Justificación de Decisiones Técnicas

## ¿Por qué se eligió la estructura arquitectónica propuesta?

Se eligió una arquitectura por capas porque es simple, mantenible y adecuada para una prueba técnica de 1 a 2 horas. La separación entre routers, servicios, modelos y esquemas permite organizar mejor el código y facilita el crecimiento del sistema.

La API expone endpoints REST mediante FastAPI. Los routers reciben la petición y delegan la lógica de negocio a la capa de servicios. La capa de servicios valida reglas del dominio, como estados permitidos y permisos sobre solicitudes u ofertas. La persistencia se maneja con SQLAlchemy.

Esta estructura evita concentrar toda la lógica en los controladores, mejora la mantenibilidad y permite probar la lógica de negocio de forma aislada.

## ¿Por qué FastAPI?

FastAPI fue elegido porque permite construir APIs REST de forma rápida, clara y con validación automática de datos usando Pydantic. Además, genera documentación Swagger automáticamente, lo cual facilita la revisión de la prueba técnica.

También es una buena opción para sistemas escalables porque soporta programación asíncrona, tipado fuerte y una integración sencilla con herramientas de autenticación, pruebas y despliegue.

## ¿Cómo maneja el sistema la seguridad de las transacciones?

El sistema implementa autenticación mediante JWT. Cada usuario debe iniciar sesión y enviar el token en el encabezado `Authorization` para acceder a los endpoints protegidos.

Las contraseñas no se guardan en texto plano. Se almacenan como hash utilizando bcrypt.

También se implementa autorización por roles:

- Los usuarios con rol `CLIENT` pueden crear solicitudes y tomar decisiones sobre ofertas.
- Los usuarios con rol `SUPPLIER` pueden crear ofertas sobre solicitudes existentes.
- El rol `ADMIN` queda disponible para futuras funcionalidades administrativas.

Adicionalmente, se valida la propiedad de los recursos. Un cliente solo puede aceptar, rechazar o contra ofertar ofertas que pertenecen a sus propias solicitudes.

## ¿Cómo se manejan las reglas de negocio?

Las reglas se manejan principalmente en la capa de servicios. Por ejemplo:

- No se permite crear ofertas sobre solicitudes ya aceptadas, cerradas o rechazadas.
- Una oferta aceptada no puede ser rechazada posteriormente.
- Cuando una oferta es aceptada, la solicitud queda en estado `ACCEPTED`.
- Cuando una oferta es aceptada, las demás ofertas pendientes de la misma solicitud se rechazan automáticamente.
- Una contraoferta cambia el estado de la oferta a `COUNTER_OFFERED` y la solicitud a `IN_NEGOTIATION`.

El uso de estados explícitos ayuda a controlar el ciclo de vida de las solicitudes y ofertas, evitando transiciones inválidas.

## ¿Cómo manejaría el crecimiento del sistema si tuviera que escalar?

Para un escenario productivo y de mayor escala, aplicaría las siguientes mejoras:

1. **Base de datos**
   - Migraría SQLite a PostgreSQL.
   - Agregaría migraciones con Alembic.
   - Optimizaría índices para búsquedas frecuentes por estado, cliente, proveedor y fecha.

2. **Procesamiento asíncrono**
   - Agregaría Redis + Celery/RQ o AWS SQS para tareas asíncronas.
   - Enviaría notificaciones por correo o mensajería cuando existan nuevas ofertas o decisiones.

3. **Escalabilidad de servicios**
   - Dockerizaría la aplicación.
   - Desplegaría en ECS, Kubernetes o una plataforma similar.
   - Separaría módulos por dominio si el sistema crece demasiado.

4. **Seguridad avanzada**
   - Renovación de tokens con refresh tokens.
   - Políticas de contraseña.
   - Auditoría de cambios críticos.
   - Rate limiting para proteger endpoints.

5. **Observabilidad**
   - Logs estructurados.
   - Métricas de rendimiento.
   - Trazabilidad distribuida.
   - Alertas para errores y latencia elevada.

6. **Calidad**
   - Pruebas unitarias y de integración.
   - Validaciones automatizadas en CI/CD.
   - Revisión obligatoria mediante pull requests.
