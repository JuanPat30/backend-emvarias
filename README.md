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

La seguridad es primordial. Todos los endpoints de la API están protegidos y requieren autenticación vía **Firebase Auth**.

### Mecanismo de Autenticación
El sistema espera un **JSON Web Token (JWT)** válido en cada petición.

1.  **Header Requerido**:
    ```http
    Authorization: Bearer <tu_token_jwt_de_firebase>
    ```
2.  **Validación**: El backend verifica la firma del token, su expiración y si ha sido revocado utilizando el SDK de `firebase-admin`.

### Configuración de Firebase
Para que el backend pueda validar los tokens, es necesario configurar las credenciales de servicio:
1.  En la [Consola de Firebase](https://console.firebase.google.com/), ir a **Configuración del proyecto > Cuentas de servicio**.
2.  Generar una nueva clave privada (archivo `.json`).
3.  Guardar este archivo en el servidor (ej. `firebase-credentials.json`). **IMPORTANTE**: No subir este archivo al control de versiones.
4.  Apuntar la variable de entorno `FIREBASE_CREDENTIALS_PATH` a la ubicación de este archivo.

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
- Credenciales de Firebase (JSON).

### Configuración del Entorno
1.  Clonar el repositorio.
2.  Crear un archivo `.env` en la raíz (usar `.env.example` como guía):
    ```env
    FLASK_ENV=dev
    PORT=5000
    GOOGLE_MAPS_API_KEY=AIzaSy...
    FIREBASE_CREDENTIALS_PATH=/app/firebase-credentials.json
    KPI_MAX_LATENCY_MINUTES=8
    ```
    *Nota: Asegúrate de que `FLASK_ENV` sea `dev` o `prod`.*

### Ejecución con Docker (Recomendado)
El proyecto está totalmente dockerizado para facilitar el despliegue.

1.  **Construir y levantar el contenedor**:
    ```bash
    docker-compose up --build
    ```
    Esto instalará las dependencias mínimas necesarias (Flask, GoogleMaps, Requests) y expondrá el servicio en el puerto `5000`.

2.  **Verificar estado**:
    La API estará disponible en `http://localhost:5000`.

### Documentación Interactiva (Swagger)
Una vez la aplicación esté corriendo, puedes acceder a la documentación interactiva y probar los endpoints directamente desde el navegador en:

👉 **`http://localhost:5000/apidocs/`**

Desde allí podrás ver los esquemas de petición/respuesta y autenticarte usando el botón "Authorize" con tu token de Firebase.
