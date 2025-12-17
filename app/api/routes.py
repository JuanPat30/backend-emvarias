from flask import Blueprint, request, jsonify
from app.core.factory import ServiceFactory
from app.core.auth import require_auth, generate_token
from app.config import Config

# Definición del Blueprint
api_bp = Blueprint('api', __name__)

@api_bp.route('/login', methods=['POST'])
def login():
    """
    Autenticación y generación de Token JWT.
    
    Verifica las credenciales y retorna un token válido por 24 horas.
    ---
    tags:
      - Autenticación
    parameters:
      - in: body
        name: body
        required: true
        description: Credenciales de usuario.
        schema:
          type: object
          required:
            - username
            - password
          properties:
            username:
              type: string
              example: admin
            password:
              type: string
              example: admin_password
    responses:
      200:
        description: Login exitoso.
        schema:
          type: object
          properties:
            token:
              type: string
              description: Token JWT (Bearer).
      401:
        description: Credenciales inválidas.
    """
    data = request.json
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({"error": "Faltan credenciales"}), 400

    if data['username'] == Config.AUTH_USERNAME and data['password'] == Config.AUTH_PASSWORD:
        token = generate_token(data['username'])
        return jsonify({"token": token}), 200
    
    return jsonify({"error": "Credenciales inválidas"}), 401

@api_bp.route('/enrich-location', methods=['POST'])
@require_auth
def enrich_location():
    """
    Servicio 1: Contextualización de Ubicación
    
    Transforma coordenadas geográficas crudas en información operativa enriquecida utilizando Google Geocoding API.
    Identifica direcciones formales y valida si el punto corresponde a una zona industrial o residencial conocida.
    
    **Autenticación:**
    Requiere un token JWT válido enviado en el header `Authorization`.
    Formato: `Authorization: Bearer <token_jwt>`
    ---
    tags:
      - Servicio 1: Contextualización
    parameters:
      - in: header
        name: Authorization
        type: string
        required: true
        description: Token JWT (Bearer Token).
      - in: body
        name: body
        required: true
        description: Coordenadas a enriquecer.
        schema:
          type: object
          required:
            - latitude
            - longitude
          properties:
            latitude:
              type: number
              format: float
              example: 6.2442
              description: Latitud geográfica.
            longitude:
              type: number
              format: float
              example: -75.5812
              description: Longitud geográfica.
    responses:
      200:
        description: Ubicación enriquecida exitosamente.
        schema:
          type: object
          properties:
            status:
              type: string
              example: success
            service:
              type: string
              example: Location Context
            data:
              type: object
              properties:
                address:
                  type: string
                  description: Dirección formateada.
                location_type:
                  type: string
                  description: Tipo de ubicación (ej. ROOFTOP, RANGE_INTERPOLATED).
                place_id:
                  type: string
                  description: ID único del lugar en Google Maps.
      401:
        description: No autorizado (Token faltante, inválido o expirado).
      500:
        description: Error interno del servidor o de la API de Google Maps.
    """
    try:
        service = ServiceFactory.get_service('enrichment')
        result = service.process(request.json)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@api_bp.route('/clean-path', methods=['POST'])
@require_auth
def clean_path():
    """
    Servicio 2: Corrección de Traza (Snap to Roads)
    
    Procesa una lista de puntos GPS crudos para eliminar ruido e imprecisiones.
    Utiliza Google Roads API para ajustar los puntos a la malla vial más probable ("Snap to Roads").
    Calcula el kilometraje exacto recorrido utilizando la fórmula matemática de Haversine entre los puntos ajustados.
    
    **Nota:** Se ha eliminado la dependencia de `geopy` en favor de una implementación nativa de cálculo de distancia.
    ---
    tags:
      - Servicio 2: Corrección de Traza
    parameters:
      - in: header
        name: Authorization
        type: string
        required: true
        description: Token JWT (Bearer Token).
      - in: body
        name: body
        required: true
        description: Lista de puntos GPS crudos (latitud, longitud y timestamp).
        schema:
          type: object
          required:
            - points
          properties:
            points:
              type: array
              description: Array de objetos con coordenadas.
              items:
                type: object
                required:
                  - lat
                  - lng
                properties:
                  lat: 
                    type: number
                    format: float
                    example: 6.2442
                  lng: 
                    type: number
                    format: float
                    example: -75.5812
                  timestamp:
                    type: string
                    format: date-time
                    example: "2023-10-27T10:00:00Z"
    responses:
      200:
        description: Ruta corregida y métricas calculadas.
        schema:
          type: object
          properties:
            status:
              type: string
              example: success
            service:
              type: string
              example: Path Correction
            data:
              type: object
              properties:
                snapped_path:
                  type: array
                  items:
                    type: object
                    properties:
                      lat:
                        type: number
                      lng:
                        type: number
                      originalIndex:
                        type: integer
                total_distance_km:
                  type: number
                  format: float
                  description: Distancia total recorrida en kilómetros.
      401:
        description: No autorizado.
      500:
        description: Error interno del servidor.
    """
    try:
        service = ServiceFactory.get_service('path_correction')
        result = service.process(request.json)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@api_bp.route('/audit-route', methods=['POST'])
@require_auth
def audit_route():
    """
    Servicio 3: Auditoría y Cálculo Predictivo
    
    Compara la ejecución real de una ruta contra la ruta teórica ideal calculada por Google Routes API (Compute Routes).
    Permite auditar la eficiencia del recorrido considerando tráfico histórico y restricciones de vías.
    ---
    tags:
      - Servicio 3: Auditoría
    parameters:
      - in: header
        name: Authorization
        type: string
        required: true
        description: Token JWT (Bearer Token).
      - in: body
        name: body
        required: true
        description: Definición de la ruta a auditar (origen, destino y paradas intermedias).
        schema:
          type: object
          required:
            - origin
            - destination
          properties:
            origin:
              type: string
              description: Dirección o coordenadas de inicio.
              example: "Parque Berrio, Medellin"
            destination:
              type: string
              description: Dirección o coordenadas de fin.
              example: "Terminal del Norte, Medellin"
            waypoints:
              type: array
              description: Lista de paradas intermedias.
              items:
                type: string
                example: "Centro Comercial Premium Plaza"
    responses:
      200:
        description: Resultados de la auditoría de ruta.
        schema:
          type: object
          properties:
            status:
              type: string
              example: success
            service:
              type: string
              example: Audit Service
            data:
              type: object
              properties:
                distance_meters:
                  type: integer
                duration_seconds:
                  type: integer
                polyline:
                  type: string
                  description: Ruta codificada (encoded polyline) para visualización en mapas.
      401:
        description: No autorizado.
      500:
        description: Error interno del servidor.
    """
    try:
        service = ServiceFactory.get_service('audit')
        result = service.process(request.json)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@api_bp.route('/visualization-layers', methods=['POST'])
@require_auth
def visualization_layers():
    """
    Servicio 4: Visualización
    
    Genera capas de datos en formato GeoJSON estándar, optimizadas para su renderizado en clientes web/móviles.
    Aplica lógica semántica para asignar colores y propiedades visuales basadas en el estado de cada punto (ej. retrasos en rojo, operación normal en verde).
    ---
    tags:
      - Servicio 4: Visualización
    parameters:
      - in: header
        name: Authorization
        type: string
        required: true
        description: Token JWT (Bearer Token).
      - in: body
        name: body
        required: true
        description: Datos de puntos y configuración de capas.
        schema:
          type: object
          required:
            - points
          properties:
            points:
              type: array
              items:
                type: object
                properties:
                  lat:
                    type: number
                    format: float
                  lng:
                    type: number
                    format: float
                  status:
                    type: string
                    enum: [ok, delay, no_signal]
                    description: Estado operativo del punto.
                  vehicle_id:
                    type: string
                  timestamp:
                    type: string
            include_geofences:
              type: boolean
              default: false
              description: Si es true, incluye polígonos de geocercas en la respuesta.
    responses:
      200:
        description: Objeto GeoJSON FeatureCollection.
        schema:
          type: object
          properties:
            status:
              type: string
              example: success
            service:
              type: string
              example: Visualization
            data:
              type: object
              properties:
                type:
                  type: string
                  example: FeatureCollection
                features:
                  type: array
                  items:
                    type: object
                    description: GeoJSON Feature
      401:
        description: No autorizado.
      500:
        description: Error interno del servidor.
    """
    try:
        service = ServiceFactory.get_service('visualization')
        result = service.process(request.json)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
