import googlemaps
from math import radians, cos, sin, asin, sqrt
from app.config import Config
from app.core.interfaces import IGeoService

class PathCorrectionService(IGeoService):
    """
    Servicio 2: Corrección y Reconstrucción de Traza
    Implementación real usando Google Roads API (Snap to Roads).
    Ref: HU-02, HU-03 [cite: 141, 142]
    """
    def __init__(self):
        self.gmaps = googlemaps.Client(key=Config.GOOGLE_API_KEY)

    def _haversine(self, lat1, lon1, lat2, lon2):
        """
        Calcula la distancia del círculo máximo entre dos puntos 
        en la tierra (especificados en grados decimales)
        """
        # Convertir grados decimales a radianes 
        lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])

        # Fórmula de haversine 
        dlon = lon2 - lon1 
        dlat = lat2 - lat1 
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * asin(sqrt(a)) 
        r = 6371000 # Radio de la tierra en metros
        return c * r

    def process(self, data: dict) -> dict:
        raw_points_dicts = data.get('points', [])
        
        # Validación HU-2: Los datos deben ser puntos discretos [cite: 195]
        if not raw_points_dicts or not isinstance(raw_points_dicts, list):
            raise ValueError("El input debe ser una lista de puntos {'lat': x, 'lng': y}")

        # Preparar datos para la API (Extraer tuplas lat, lng)
        path = [(p['lat'], p['lng']) for p in raw_points_dicts]
        
        # La API de Roads acepta máx 100 puntos por llamada. 
        # Aquí implementamos lógica de "Chunking" básica para robustez.
        snapped_points = []
        chunk_size = 100
        
        try:
            for i in range(0, len(path), chunk_size):
                chunk = path[i:i + chunk_size]
                # interpolate=True rellena huecos en túneles/pérdida de señal (HU-02) [cite: 63]
                response = self.gmaps.snap_to_roads(path=chunk, interpolate=True)
                snapped_points.extend(response)
        except Exception as e:
             raise Exception(f"Error en Roads API: {str(e)}")

        # Procesar respuesta para limpiar formato
        cleaned_path = []
        total_distance_meters = 0.0
        
        for index, point in enumerate(snapped_points):
            lat = point['location']['latitude']
            lng = point['location']['longitude']
            cleaned_path.append({'lat': lat, 'lng': lng, 'originalIndex': point.get('originalIndex')})
            
            # Cálculo de Kilometraje Exacto (HU-03) [cite: 60, 142]
            # Sumamos la distancia entre el punto actual y el anterior
            if index > 0:
                prev_lat = snapped_points[index-1]['location']['latitude']
                prev_lng = snapped_points[index-1]['location']['longitude']
                # Usamos haversine manual para evitar dependencia de geopy
                distance = self._haversine(prev_lat, prev_lng, lat, lng)
                total_distance_meters += distance

        return {
            "status": "success",
            "service": "Path Correction",
            "meta": {
                "original_points": len(path),
                "snapped_points": len(cleaned_path),
                "interpolated_points": len(cleaned_path) - len([p for p in cleaned_path if p['originalIndex'] is not None])
            },
            "data": {
                "snapped_path": cleaned_path,
                "total_distance_km": round(total_distance_meters / 1000, 3) # Kilometraje auditado
            }
        }
