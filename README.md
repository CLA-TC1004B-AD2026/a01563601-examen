# Examen: Sistema de Estacionamiento Inteligente (CRUD + Productor, SQLite)

## Contexto

Un estacionamiento pequeño tiene 3 espacios, cada uno con un sensor de presencia que detecta si está libre u ocupado. Van a construir el servicio web que administra esa información y el proceso que simula los sensores enviando los cambios de estado, siguiendo el mismo patrón visto en clase (servicio web con CRUD en SQLite, más un productor que alimenta los datos de forma automática).

## Archivo de partida

Ya tienen `setup_estacionamiento.py`, que crea la base de datos `estacionamiento.db` con la tabla `espacios` (id, numero, estado, timestamp) y agrega los 3 espacios iniciales, todos en estado `libre`. Córranlo una sola vez antes de empezar:

```bash
python3 setup_estacionamiento.py
```

No modifiquen este archivo: todo lo que falta se construye en los dos archivos nuevos descritos abajo, que leen y escriben sobre la misma base de datos `estacionamiento.db`.

## Qué deben entregar

### 1. `api_estacionamiento.py`

Un servicio web con Flask que exponga las siguientes rutas sobre la tabla `espacios`:

| Método | Ruta | Qué debe hacer |
|---|---|---|
| GET | `/espacios` | Devolver todos los espacios, con su número, estado y timestamp |
| GET | `/espacios/<id>` | Devolver un espacio por su id, o un error 404 si no existe |
| GET | `/espacios/disponibles` | Devolver únicamente los espacios cuyo estado sea `libre` (debe ser una consulta SQL con `WHERE`, no traer todos los espacios y filtrarlos después en Python) |
| POST | `/espacios` | Crear un espacio nuevo (número y estado inicial) |
| PUT | `/espacios/<id>` | Actualizar el estado de un espacio (por ejemplo, de `libre` a `ocupado`), actualizando también su `timestamp` al momento del cambio |
| DELETE | `/espacios/<id>` | Eliminar un espacio |

Nota importante de orden: en Flask, la ruta `/espacios/disponibles` debe definirse antes que `/espacios/<id>`, o `disponibles` se interpretará como un valor de `<id>` y nunca se alcanzará esa ruta.

### 2. `productor_estacionamiento.py`

Un script independiente que simule los sensores de presencia:

- Cada cierto intervalo (por ejemplo, cada 5 segundos), debe elegir un espacio al azar y cambiar su estado (de `libre` a `ocupado`, o de `ocupado` a `libre`).
- El cambio debe hacerse llamando al servicio web (un `PUT /espacios/<id>`), no escribiendo directamente en `estacionamiento.db`. La idea es que el productor se comporte como lo haría un sensor real, que solo tiene acceso a la red, no a la base de datos.
- Debe correr en un ciclo (como el ejemplo de `productor_sensor.py`), hasta que se detenga con Ctrl+C.

## Cómo se va a probar

Con `api_estacionamiento.py` corriendo en una terminal y `productor_estacionamiento.py` en otra, los siguientes comandos (ejecutados desde una tercera terminal) deben funcionar correctamente:

```bash
# Ver todos los espacios
curl http://localhost:5003/espacios

# Ver solo los disponibles
curl http://localhost:5003/espacios/disponibles

# Ver un espacio por id
curl http://localhost:5003/espacios/1

# Marcar el espacio 1 como ocupado manualmente
curl -X PUT http://localhost:5003/espacios/1 \
  -H "Content-Type: application/json" \
  -d '{"estado": "ocupado"}'

# Crear un cuarto espacio
curl -X POST http://localhost:5003/espacios \
  -H "Content-Type: application/json" \
  -d '{"numero": 4, "estado": "libre"}'

# Eliminar el espacio 4
curl -X DELETE http://localhost:5003/espacios/4
```

Si dejan correr el productor un par de minutos, al repetir `curl http://localhost:5003/espacios` el estado de algunos espacios debe ir cambiando solo, sin que nadie más lo haga manualmente.

## Restricciones

- Deben usar SQLite (el archivo `estacionamiento.db` que genera `setup_estacionamiento.py`), no otra base de datos.
- El servicio web debe correr en el puerto 5003, para no chocar con los ejemplos vistos en clase si los dejan corriendo al mismo tiempo.
- El productor debe comunicarse con la base de datos únicamente a través del servicio web (con `requests`), nunca abriendo `estacionamiento.db` directamente.

## Rúbrica de evaluación

| Criterio | Puntos | Completo | Parcial | No cumple |
|---|---|---|---|---|
| CRUD básico (GET todos, GET por id, POST, DELETE) | 30 | Las cuatro rutas funcionan correctamente, incluyendo el error 404 cuando el id no existe | Las rutas existen pero alguna no maneja bien un caso de error (por ejemplo, id inexistente) | Falta alguna de las cuatro rutas, o no responden con el formato esperado |
| PUT que actualiza estado y timestamp | 15 | Actualiza correctamente el estado y refresca el timestamp al momento del cambio | Actualiza el estado pero no refresca el timestamp, o viceversa | La ruta no existe o no modifica realmente el registro |
| `GET /espacios/disponibles` con consulta filtrada en SQL | 20 | La consulta usa `WHERE estado = 'libre'` directamente en SQL, y la ruta está declarada antes que `/espacios/<id>` | La ruta funciona pero filtra en Python después de traer todos los registros | La ruta no existe, o devuelve resultados incorrectos |
| Productor que cambia estados automáticamente vía la API | 25 | El productor corre en ciclo, elige espacios al azar y los actualiza exclusivamente a través de `PUT` al servicio web | El productor cambia los estados automáticamente, pero escribe directo en la base de datos en vez de usar la API | No hay productor funcional, o no modifica los datos de forma automática |
| Manejo de errores y formato de respuestas (JSON, códigos HTTP) | 10 | Todas las rutas devuelven JSON y códigos HTTP apropiados (200, 201, 404, 400) | La mayoría de las rutas lo hace, con alguna inconsistencia | Las respuestas no usan JSON de forma consistente, o los códigos HTTP no reflejan lo que pasó |
| **Total** | **100** | | | |
