# Ejercicio 3 — Docker Compose: Aplicación Multi-Servicio

**Asignatura:** Infraestructura para TI — UTB  
**Nivel:** Intermedio | **Tema:** Docker Compose

## Arquitectura

```
Internet → Nginx (puerto 80) → Flask API (puerto 5000) → PostgreSQL + Redis
```

| Servicio | Imagen           | Responsabilidad                          | Red(es)            |
|----------|------------------|------------------------------------------|--------------------|
| db       | postgres:15-alpine | Base de datos con datos iniciales       | backend            |
| redis    | redis:7-alpine   | Caché y contador de visitas              | backend            |
| app      | Imagen propia    | API Flask con /health, /productos, /     | backend + frontend |
| nginx    | nginx:alpine     | Proxy inverso, expone puerto 80 público  | frontend           |

## Estructura del proyecto

```
Ejercicio3/
├── app/
│   ├── app.py           # API Flask
│   ├── Dockerfile
│   └── requirements.txt
├── db/
│   └── init.sql         # Tablas y datos de prueba
├── nginx/
│   └── nginx.conf       # Proxy inverso
├── .env                 # Variables de entorno (contraseñas, etc.)
├── docker-compose.yml
└── README.md
```

## Cómo ejecutar

```bash
# Levantar todos los servicios
docker compose up -d

# Ver logs en tiempo real
docker compose logs -f

# Detener servicios (conserva volúmenes)
docker compose down

# Detener y eliminar volúmenes
docker compose down -v
```

## Endpoints disponibles

Todos los endpoints son accesibles a través de Nginx en `http://localhost`:

| Método | Ruta        | Descripción                                  |
|--------|-------------|----------------------------------------------|
| GET    | `/`         | Contador de visitas (almacenado en Redis)     |
| GET    | `/productos`| Lista de productos desde PostgreSQL           |
| GET    | `/health`   | Estado de conectividad con Redis y DB         |

### Ejemplos

```bash
curl http://localhost/
curl http://localhost/productos
curl http://localhost/health
```

## Variables de entorno

El archivo `.env` centraliza todas las configuraciones. Nunca se hardcodean contraseñas en `docker-compose.yml`.

| Variable          | Descripción                  |
|-------------------|------------------------------|
| POSTGRES_DB       | Nombre de la base de datos   |
| POSTGRES_USER     | Usuario de PostgreSQL        |
| POSTGRES_PASSWORD | Contraseña de PostgreSQL     |
| DB_HOST           | Hostname del servicio db     |
| REDIS_HOST        | Hostname del servicio redis  |

## Healthchecks y dependencias

- `db` y `redis` tienen healthchecks configurados.
- `app` espera a que ambos estén saludables (`condition: service_healthy`) antes de arrancar.
- `nginx` espera a que `app` esté levantado.

## Redes

| Red      | Subnet          | Servicios              |
|----------|-----------------|------------------------|
| backend  | 172.20.0.0/24   | db, redis, app         |
| frontend | 172.21.0.0/24   | app, nginx             |

## Volúmenes nombrados

| Volumen       | Servicio | Propósito                        |
|---------------|----------|----------------------------------|
| postgres_data | db       | Persistencia de datos PostgreSQL |
| redis_data    | redis    | Persistencia de datos Redis      |

## Preguntas de análisis

1. **¿Qué ocurre si eliminas `depends_on` con `condition: service_healthy`?**  
   La API Flask arrancaría antes de que PostgreSQL o Redis estén listos, produciendo errores de conexión al intentar atender las primeras peticiones. Se puede verificar eliminando el bloque `depends_on` y ejecutando `curl http://localhost/productos` inmediatamente después de `docker compose up -d`.

2. **¿Cómo se resuelven los nombres de servicio como hostnames?**  
   Docker incluye un servidor DNS interno (127.0.0.11) que resuelve los nombres de los servicios (ej. `db`, `redis`) al IP del contenedor correspondiente dentro de la misma red. Los contenedores en redes distintas no pueden resolver nombres entre sí.

3. **¿Diferencia entre `docker compose down` y `docker compose down -v`?**  
   `docker compose down` detiene y elimina los contenedores y las redes, pero conserva los volúmenes nombrados (los datos persisten). `docker compose down -v` también elimina los volúmenes, borrando todos los datos almacenados.

4. **¿Cómo escalar el servicio `app` a 3 instancias?**  
   Con `docker compose up -d --scale app=3`. La limitación es que el servicio no puede tener un puerto publicado fijo (`ports`) al escalar más de una instancia; Nginx seguiría balanceando hacia `app:5000` usando el DNS interno de Docker (round-robin entre las 3 réplicas).
