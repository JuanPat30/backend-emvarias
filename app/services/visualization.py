import json
from app.core.interfaces import IGeoService

class VisualizationLayerService(IGeoService):
    """
    Servicio 4: Capas de Visualización Inteligente
    Genera GeoJSON estándar y lógica de colores semánticos.
    Ref: HU-06, HU-07 [cite: 146, 147]
    """
    def process(self, data: dict) -> dict:
        # Input esperado: Lista de puntos con metadatos de estado
        points_data = data.get('points', [])
        
        features = []
        
        for point in points_data:
            lat = point.get('lat')
            lng = point.get('lng')
            status = point.get('status', 'ok') # ok, delay, no_signal
            
            # HU-06: Lógica de Colores Semánticos [cite: 146]
            color = "#00FF00" # Verde (OK)
            if status == 'delay':
                color = "#FF0000" # Rojo (Retraso)
            elif status == 'no_signal':
                color = "#808080" # Gris (Sin Señal)
            
            # Crear Feature GeoJSON
            feature = {
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [lng, lat] # GeoJSON usa [Lon, Lat]
                },
                "properties": {
                    "marker-color": color,
                    "status": status,
                    "timestamp": point.get('timestamp'),
                    "vehicle_id": point.get('vehicle_id')
                }
            }
            features.append(feature)
            
        # HU-4.1: Definición de Geocercas para alertas (Ejemplo de estructura) [cite: 147]
        # En una implementación completa, esto vendría de una BD o del input
        geofences_layer = {
             "type": "Feature",
             "geometry": {
                 "type": "Polygon",
                 "coordinates": [] # Coordenadas del polígono de bolseo
             },
             "properties": {
                 "type": "alert_zone",
                 "threshold": "25_percent_completion"
             }
        }

        # Construcción final del objeto GeoJSON (HU-07)
        geojson_collection = {
            "type": "FeatureCollection",
            "features": features,
            "custom_layers": [geofences_layer] if data.get('include_geofences') else []
        }
        
        return {
            "status": "success",
            "service": "Visualization",
            "data": geojson_collection
        }