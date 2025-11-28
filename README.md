# Emvarias GeoSpatial Intelligence Backend

Este proyecto implementa la arquitectura de microservicios geoespaciales para la optimización de flotas, actuando como una "capa de inteligencia intermedia" entre Urbetrack y las plataformas de visualización.

El sistema utiliza **Google Maps Platform** para procesar datos de telemetría, corregir rutas, auditar eficiencia y generar visualizaciones.

## 🏗 Arquitectura

El proyecto sigue una arquitectura basada en **SOLID** y **Programación Orientada a Objetos (POO)**.
- **Factory Pattern**: Utilizado en `app/core/factory.py` para instanciar dinámicamente los servicios (`enrichment`, `path`, `audit`, `visualization`).
- **Interfaces**: Todos los servicios heredan de `IGeoService`, garantizando consistencia.
- **Configuración**: Uso estricto de variables de entorno (12-Factor App).
- **Seguridad**: Autenticación vía JWT con Firebase Auth.

## 🔐 Autenticación

Todos los endpoints están protegidos y requieren un token JWT válido de Firebase.
Se debe enviar el header: `Authorization: Bearer <token_jwt>`

### Configuración de Firebase
1. Crear un proyecto en la [Consola de Firebase](https://console.firebase.google.com/).
2. Ir a **Configuración del proyecto > Cuentas de servicio**.
3. Generar una nueva clave privada. Se descargará un archivo JSON.
4. Guardar este archivo (ej. `firebase-credentials.json`) en una ubicación segura (NO subir al repositorio).
5. Configurar la ruta en las variables de entorno.

## 🚀 Endpoints Implementados

La documentación interactiva (Swagger) está disponible en `/apidocs/` al correr el proyecto.

| Endpoint | HU Relacionada | Descripción | Auth |
|----------|----------------|-------------|------|
| `POST /api/v1/enrich-location` | HU-0, HU-1 | Contextualización de ubicación y validación de puntos industriales. | 🔒 |
| `POST /api/v1/clean-path` | HU-0, HU-2 | Corrección de traza (Snap to Roads) y cálculo de kilometraje exacto. | 🔒 |
| `POST /api/v1/audit-route` | HU-0, HU-3.1 | Auditoría de eficiencia y cálculo predictivo (Routes API). | 🔒 |
| `POST /api/v1/visualization-layers` | HU-0, HU-4 | Generación de GeoJSON semántico y geocercas de progreso. | 🔒 |

## 🛠 Instalación y Ejecución

### Prerrequisitos
- Python 3.8+
- API Key de Google Maps Platform válida
- Proyecto de Firebase configurado

### Pasos
1. **Clonar el repositorio**
   ```bash
   git clone <repo-url>
   cd emvarias-geo-backend
   ```
2. **Crear entorno virtual**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```
3. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```
4. **Configurar variables de entorno**
   Crea un archivo `.env` basado en `.env.example` y añade tus credenciales:
   ```env
   GOOGLE_MAPS_API_KEY=AIzaSy...
   FIREBASE_CREDENTIALS_PATH=./firebase-credentials.json
   ```
5. **Ejecutar la aplicación**
   ```bash
   python run.py
