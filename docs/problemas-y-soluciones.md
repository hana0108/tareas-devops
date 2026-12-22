# Problemas encontrados y soluciones

Plantilla: añade una fila por cada problema real que encuentres mientras sigues el proyecto.
Esta tabla demuestra que ejecutaste el trabajo y sabes diagnosticar.

| Fecha | Fase | Síntoma (qué viste) | Cómo lo investigué | Causa | Solución |
|---|---|---|---|---|---|
| AAAA-MM-DD | Docker | `port is already allocated` al levantar la API | `docker ps`, `ss -ltnp \| grep 8000` | Otro proceso usaba el puerto 8000 | Detener el proceso o cambiar el puerto publicado |
| AAAA-MM-DD | Kubernetes | Pod en `ImagePullBackOff` | `kubectl describe pod` (sección Events) | La imagen no estaba cargada en kind | `kind load docker-image ...` |
