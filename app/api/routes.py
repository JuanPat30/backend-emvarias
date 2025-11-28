from flask import Blueprint, request, jsonify
from app.core.factory import ServiceFactory
from app.core.auth import require_auth

# Definición del Blueprint
api_bp = Blueprint('api', __name__)

@api_bp.route('/enrich-location', methods=['POST'])
@require_auth
def enrich_location():
    """
    Servicio 1: Contextualización de Ubicación
    Transforma coordenadas en información operativa enriquecida.
    ---
    tags:
      - Servicio 1: Contextualización
    parameters:
      - in: header
        name: Authorization
        type: string
        required: true
        description: Bearer Token (Firebase JWT)
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            latitude:
              type: number
            longitude:
              type: number
    responses:
      200:
        description: Ubicación enriquecida y validada.
      401:
        description: No autorizado (Token faltante o inválido).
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
    Limpia el ruido del GPS y ajusta los puntos a la malla vial.
    ---
    tags:
      - Servicio 2: Corrección de Traza
    parameters:
      - in: header
        name: Authorization
        type: string
        required: true
        description: Bearer Token (Firebase JWT)
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            points:
              type: array
              items:
                type: object
                properties:
                  lat: 
                    type: number
                  lng: 
                    type: number
                  timestamp:
                    type: string
    responses:
      200:
        description: Ruta corregida y kilometraje exacto.
      401:
        description: No autorizado.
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
    Compara ejecución real vs teórica (Compute Routes).
    ---
    tags:
      - Servicio 3: Auditoría
    parameters:
      - in: header
        name: Authorization
        type: string
        required: true
        description: Bearer Token (Firebase JWT)
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            origin:
              type: string
            destination:
              type: string
            waypoints:
              type: array
              items:
                type: string
    responses:
      200:
        description: Métricas de eficiencia y polilínea.
      401:
        description: No autorizado.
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
    Genera GeoJSON optimizado para frontend con lógica semántica.
    ---
    tags:
      - Servicio 4: Visualización
    parameters:
      - in: header
        name: Authorization
        type: string
        required: true
        description: Bearer Token (Firebase JWT)
    responses:
      200:
        description: Objeto GeoJSON listo para pintar.
      401:
        description: No autorizado.
    """
    try:
        service = ServiceFactory.get_service('visualization')
        result = service.process(request.json)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
