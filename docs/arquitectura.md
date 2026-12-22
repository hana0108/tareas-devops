# Arquitectura y decisiones de diseño

## Componentes

| Componente | Responsabilidad | Cómo se ejecuta |
|---|---|---|
| API (FastAPI) | Expone el CRUD de tareas y los endpoints de salud | Contenedor `tareas-api`, 2 réplicas en Kubernetes |
| PostgreSQL 17 | Persiste las tareas | 1 réplica con un PersistentVolumeClaim |
| Service `api` | Punto de acceso estable y balanceo hacia los Pods de la API | ClusterIP, puerto 80 a 8000 |
| Service `postgres` | Nombre DNS estable de la base de datos | ClusterIP, puerto 5432 |
| ConfigMap / Secret | Configuración y contraseña, fuera de la imagen | Variables de entorno en los Pods |
| Clúster kind | Kubernetes local (1 control-plane y 2 workers) | Creado con Terraform |
| GitHub Actions | CI (pruebas, imagen) y despliegue de prueba | Runners de GitHub |
| GHCR | Registro de imágenes | `ghcr.io/USUARIO/tareas-api:sha-xxxxxxx` |
| Runner propio | CD hacia el clúster local | Máquina del desarrollador |

## Diagrama

```mermaid
flowchart TB
    subgraph Desarrollo
        A[Código en Git] --> B[GitHub Actions CI]
    end
    B -->|imagen sha-xxxxxxx| C[(GHCR)]
    C --> D[Runner propio CD]
    D -->|kubectl set image| E
    subgraph E[Clúster kind namespace tareas]
        F[Service api] --> G[Deployment api x2]
        G --> H[Service postgres]
        H --> I[Deployment postgres]
        I --> J[(PVC)]
    end
    T[Terraform] -.crea.-> E
```

## Decisiones de diseño

| Decisión | Motivo | Alternativa considerada |
|---|---|---|
| Probes separadas `/salud` (liveness) y `/listo` (readiness) | Si cae la base, la API deja de recibir tráfico pero no se reinicia en bucle | Una sola sonda: reiniciaría la API sin arreglar nada |
| La API reintenta la conexión al arrancar | En contenedores la base puede tardar en estar disponible | Confiar solo en `depends_on` |
| PostgreSQL como Deployment `Recreate` con PVC | Sencillo y suficiente para aprender; un volumen RWO admite un solo Pod | StatefulSet (la opción habitual en producción) |
| `maxUnavailable: 0` en la API | Una actualización fallida no reduce la capacidad | Valores por defecto |
| Imagen etiquetada con el commit (`sha-xxxxxxx`) | Trazabilidad y despliegues reproducibles | `latest`, que no identifica el código |
| Terraform gestiona solo el clúster | Es la herramienta adecuada para infraestructura; las apps van con manifiestos | Proveedor `kubernetes` en la misma ejecución |
| Contraseña como Secret creado fuera del repositorio | No exponer credenciales en Git | Secret en YAML versionado |
| CD con runner propio, cerrado a pushes en `main` | Un servidor de GitHub no alcanza el clúster local | Despliegue manual, o GitOps |

## Limitaciones conocidas

- Los Secrets de Kubernetes están en base64, no cifrados en reposo.
- Sin migraciones de base de datos (se usa `create_all`); en producción se usaría Alembic.
- Sin autenticación en la API ni TLS.
- El proveedor de Terraform para kind reemplaza el clúster ante cambios estructurales.
- El clúster local es de un solo anfitrión: no hay alta disponibilidad real.
