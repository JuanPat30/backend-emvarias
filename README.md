# Emvarias GeoSpatial Intelligence Backend

Este proyecto implementa una arquitectura de microservicios geoespaciales diseñada para optimizar la gestión de flotas, actuando como una "capa de inteligencia intermedia" avanzada entre plataformas de seguimiento (como Urbetrack) y sistemas de visualización.

El núcleo del sistema utiliza la potencia de **Google Maps Platform** para procesar telemetría en tiempo real, corregir trazas GPS, auditar la eficiencia de rutas y generar capas de visualización semántica.

## 🏗 Arquitectura y Diseño

El proyecto está construido siguiendo principios de ingeniería de software robustos:

- **Principios SOLID y POO**: Estructura modular y extensible.
- **Factory Pattern**: Implementado en `app/core/factory.py` para la instanciación dinámica y desacoplada de servicios (`enrichment`, `path_correction`, `audit`, `visualization`).
- **Interfaces**: Todos los servicios implementan la interfaz `IGeoService`, garantizando un contrato único y consistencia en la ejecución.
- **12-Factor App**: Configuración estricta a través de variables de entorno para portabilidad entre entornos (Dev, Prod).
- **Eficiencia**: Se han optimizado las dependencias para mantener el contenedor ligero, utilizando implementaciones matemáticas nativas (fórmula Haversine) en lugar de librerías pesadas externas para cálculos geodésicos.

## 🔐 Autenticación y Seguridad

La seguridad es primordial. Todos los endpoints de la API (excepto `/login`) están protegidos y requieren autenticación vía **JWT**.

### Mecanismo de Autenticación
El sistema utiliza JSON Web Tokens (JWT) generados localmente.

1.  **Obtención del Token**:
    Realizar una petición `POST` al endpoint `/api/v1/login` utilizando **Basic Auth**.
    *   **Header**: `Authorization: Basic <base64(user:pass)>`
    *   **Body**: Vacío.

    Respuesta exitosa:
    ```json
    {
      "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
    }
    ```

2.  **Uso del Token**:
    Incluir el token en el header `Authorization` de cada petición subsiguiente.
    ```http
    Authorization: Bearer <tu_token_jwt>
    ```

3.  **Validación**: El backend verifica la firma del token (HMAC SHA256) y su expiración utilizando la clave secreta configurada.

## ✅ Calidad de Código y Tests

El proyecto incluye una suite completa de **tests unitarios** que garantizan la estabilidad de los servicios core.

### Pipeline de Pruebas Automáticas (Docker)
El `Dockerfile` implementa un patrón **Multi-Stage Build** que ejecuta los tests automáticamente antes de generar la imagen final.
*   Si los tests fallan, la imagen no se construye y el despliegue se detiene.
*   Esto asegura que **nunca se despliegue código roto**.

### Ejecución Manual de Tests
Para ejecutar los tests localmente dentro del contenedor:
```bash
# Opción 1: Durante el build (recomendado)
docker-compose up --build

# Opción 2: En un contenedor activo
docker-compose exec backend pytest
```

## 🚀 Servicios y Endpoints (Granular)

La API expone 4 servicios principales. A continuación se detalla cada uno.

### 1. Servicio de Contextualización (`/api/v1/enrich-location`)
Transforma coordenadas crudas en información operativa valiosa.

-   **Objetivo**: Validar si un punto GPS corresponde a una dirección real, un edificio o una zona específica.
-   **Método**: `POST`
-   **Input**:
    ```json
    {
      "latitude": 6.2442,
      "longitude": -75.5812
    }
    ```
-   **Proceso**: Consulta la **Google Geocoding API** para obtener detalles del lugar y tipo de ubicación.
-   **Output**: Dirección formateada, `place_id`, y tipo de ubicación (ej. `ROOFTOP`).

### 2. Servicio de Corrección de Traza (`/api/v1/clean-path`)
Limpia el ruido inherente a los dispositivos GPS y ajusta la ruta a la realidad vial.

-   **Objetivo**: Obtener una ruta "limpia" ajustada a las calles y calcular el kilometraje real recorrido con alta precisión.
-   **Método**: `POST`
-   **Input**: Lista de puntos crudos con timestamp.
    ```json
    {
      "points": [
        {"lat": 6.2, "lng": -75.5, "timestamp": "..."},
        ...
      ]
    }
    ```
-   **Proceso**:
    1.  Utiliza **Google Roads API (Snap to Roads)** para alinear los puntos a la malla vial.
    2.  Calcula la distancia total recorriendo los puntos ajustados y aplicando la **fórmula de Haversine** (implementación nativa optimizada) para sumar la distancia geodésica entre cada segmento.
-   **Output**: Array de puntos ajustados (`snapped_path`) y `total_distance_km`.

### 3. Servicio de Auditoría (`/api/v1/audit-route`)
Compara la realidad contra la teoría para medir eficiencia.

-   **Objetivo**: Determinar qué tan eficiente fue un recorrido comparándolo con la ruta óptima calculada por Google.
-   **Método**: `POST`
-   **Input**: Origen, destino y paradas intermedias.
    ```json
    {
      "origin": "Punto A",
      "destination": "Punto B",
      "waypoints": ["Punto C", "Punto D"]
    }
    ```
-   **Proceso**: Consulta **Google Routes API (Compute Routes)** para obtener la ruta teórica considerando tráfico histórico.
-   **Output**: Métricas ideales (`distance_meters`, `duration_seconds`) y la `polyline` codificada de la ruta óptima.

### 4. Servicio de Visualización (`/api/v1/visualization-layers`)
Prepara los datos para ser consumidos y pintados por el frontend.

-   **Objetivo**: Generar capas **GeoJSON** estándar con lógica semántica aplicada (colores, estados).
-   **Método**: `POST`
-   **Input**: Puntos con estado operativo.
    ```json
    {
      "points": [
        {"lat": 6.2, "lng": -75.5, "status": "delay", "vehicle_id": "V-01"}
      ],
      "include_geofences": true
    }
    ```
-   **Proceso**: Transforma los datos en `FeatureCollection` de GeoJSON. Asigna propiedades visuales como `marker-color` basado en el estado (Rojo para 'delay', Verde para 'ok', etc.).
-   **Output**: Objeto GeoJSON listo para ser renderizado por librerías de mapas (Leaflet, Mapbox, Google Maps JS).

## 🛠 Instalación y Despliegue

### Prerrequisitos
- **Docker** y **Docker Compose** instalados.
- API Key de Google Maps Platform válida.

### Configuración del Entorno
1.  Clonar el repositorio.
2.  Crear un archivo `.env` en la raíz (usar `.env.example` como guía):
    ```env
    FLASK_ENV=dev
    PORT=5000
    GOOGLE_MAPS_API_KEY=AIzaSy...
    
    # Auth
    JWT_SECRET_KEY=cambia_esta_clave_secreta
    AUTH_USERNAME=admin
    AUTH_PASSWORD=admin_password

    KPI_MAX_LATENCY_MINUTES=8
    ```
    *Nota: Asegúrate de que `FLASK_ENV` sea `dev` o `prod`.*

### Ejecución con Docker (Recomendado)
El proyecto está totalmente dockerizado y optimizado para producción.

1.  **Construir y levantar el contenedor**:
    ```bash
    docker-compose up --build
    ```
    El contenedor utiliza **Gunicorn** como servidor de producción, configurado para alta concurrencia.
    *   Puerto Interno: `8080` (Estándar Cloud Run).
    *   Puerto Mapeado: `8080` (Para acceso local y paridad con prod).

2.  **Verificar estado**:
    La API estará disponible en `http://localhost:8080`.

### Despliegue en Google Cloud Run
Este proyecto es "Cloud Run Ready". El `Dockerfile` incluye optimizaciones como usuario no-root, variables de entorno preconfiguradas y gestión de workers vía `gunicorn_conf.py`.

Para desplegar:
```bash
# 1. Build y Push de la imagen (usando Cloud Build o Docker local)
gcloud builds submit --tag gcr.io/TU_PROYECTO/emvarias-backend

# 2. Desplegar en Cloud Run
gcloud run deploy emvarias-backend \
  --image gcr.io/TU_PROYECTO/emvarias-backend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GOOGLE_MAPS_API_KEY=tu_api_key,JWT_SECRET_KEY=tu_secreto,AUTH_USERNAME=admin,AUTH_PASSWORD=tu_password
```

### Documentación Interactiva (Swagger)
Una vez la aplicación esté corriendo, puedes acceder a la documentación interactiva y probar los endpoints directamente desde el navegador en:

👉 **`http://localhost:8080/apidocs/`**

Desde allí podrás ver los esquemas de petición/respuesta y autenticarte usando el botón "Authorize". Primero genera un token en `/login` y luego úsalo en el formato `Bearer <token>`.
